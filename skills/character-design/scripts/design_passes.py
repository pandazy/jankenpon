#!/usr/bin/env python3
"""Make the design-review passes of one character render, and measure them.

Read-only on the input. Python 3.8+ standard library only.

Usage:
  python3 -I -B design_passes.py IMAGE.png --out DIR [--bg auto|alpha|#rrggbb] [--tol 32]
                                 [--head TOP,BOTTOM] [--thumb 48] [--json]

IMAGE.png is one character on transparency (best) or on a flat color that no part of the
character uses. Writes into DIR (use one DIR per pose and round):
  silhouette.png  the character filled black on white: does the pose read with no detail?
  values.png      the character in 3 value groups (dark, mid, light): do the big masses separate?
  thumb.png       the silhouette shrunk to --thumb px tall, then blown up again: the
                  game-sprite or far-away read.
  ruler.png       only with --head: the render with a line every head height, from the top
                  of the head. TOP is the first row of the head and BOTTOM the last row of
                  the chin, both counted in the PNG's pixels and both included.

Prints the measures (markdown, or JSON with --json): the character's box, its height in
heads, the share of each value group, the value spread, the largest patch of one value
group, the main hue families, and two silhouette measures. Each "flag" is a hint for the
eye check, not a verdict.

Exit codes: 0 done; 2 bad input (no file, not a PNG this script can read, bad option,
cannot write DIR); 3 no character found (the background is not flat, or nothing differs
from it).
"""
import argparse
import colorsys
import json
import os
import secrets
import struct
import sys
import zlib

PNG_SIG = b'\x89PNG\r\n\x1a\n'
# Value groups on luma 0-255: dark < 85 <= mid < 170 <= light.
DARK, LIGHT = 85, 170
GROUPS = ('dark', 'mid', 'light')
HUES = ('red', 'orange', 'yellow', 'yellow-green', 'green', 'teal', 'cyan', 'azure', 'blue',
        'violet', 'magenta', 'pink')  # 30-degree families, starting at hue 345
CHROMA_MIN = 0.15  # chroma (max - min channel, 0-1) below this counts as neutral, so navy reads as a dark
GROUP_RGB = ((40, 40, 40), (128, 128, 128), (225, 225, 225))  # by group index
PASS_FILES = ('silhouette.png', 'values.png', 'thumb.png', 'ruler.png')
PATCH_FLAG = 0.35    # largest value patch share that raises the merge flag
SPREAD_FLAG = 0.45   # value spread under this raises the flat flag
THIN_SHARE = 0.012   # a dark stroke this thin (share of the box height, at least 2 px) is a line;
                     # covers outer contours up to about 1% of the figure's height
NEAR_MIN = 4         # a pixel this close to the background (max channel difference) is noise, not "near"


class InputError(Exception):
    """The input file or an option is not usable (exit 2)."""


class NotFound(Exception):
    """No character could be told from the background (exit 3)."""


def chunk(kind, body):
    """One PNG chunk: length, type, body and CRC."""
    return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body) & 0xffffffff)


def read_png(path):
    """(width, height, rows): rows is a list of lists of (r, g, b, a) tuples.

    Reads 8-bit, non-interlaced PNGs of every color type (gray, RGB, palette, gray+alpha, RGBA)."""
    with open(path, 'rb') as fh:
        data = fh.read()
    if data[:8] != PNG_SIG:
        raise InputError(f'not a PNG: {path}')
    pos, idat, palette, trns, ihdr = 8, [], None, None, None
    while pos + 8 <= len(data):
        length, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b'IHDR':
            if len(body) != 13:
                raise InputError('PNG IHDR chunk is truncated')
            ihdr = struct.unpack('>IIBBBBB', body)
        elif kind == b'PLTE':
            if len(body) % 3 or not body:
                raise InputError('PNG PLTE chunk is not a whole number of colors')
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b'tRNS':
            trns = body
        elif kind == b'IDAT':
            idat.append(body)
        elif kind == b'IEND':
            break
    if ihdr is None:
        raise InputError('PNG has no IHDR chunk')
    w, h, depth, ctype, _, _, interlace = ihdr
    if w == 0 or h == 0:
        raise InputError('PNG has zero width or height')
    if depth != 8 or interlace != 0 or ctype not in (0, 2, 3, 4, 6):
        raise InputError(f'unsupported PNG (bit depth {depth}, color type {ctype}, interlace {interlace}); '
                         'save it as 8-bit, non-interlaced')
    if ctype == 3 and not palette:
        raise InputError('palette PNG has no PLTE chunk')
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    try:
        raw = zlib.decompress(b''.join(idat))
    except zlib.error as e:
        raise InputError(f'PNG data is corrupt: {e}')
    stride = w * channels
    if len(raw) < h * (stride + 1):
        raise InputError('PNG data is shorter than its size says')
    rows, prev = [], bytearray(stride)
    for y in range(h):
        start = y * (stride + 1)
        line = unfilter(raw[start], bytearray(raw[start + 1:start + 1 + stride]), prev, channels)
        rows.append(to_rgba(line, w, ctype, palette, trns))
        prev = line
    return w, h, rows


def unfilter(ftype, line, prev, bpp):
    """Undo one scanline's PNG filter (in place); returns the line."""
    n = len(line)
    if ftype == 1:
        for i in range(bpp, n):
            line[i] = (line[i] + line[i - bpp]) & 255
    elif ftype == 2:
        for i in range(n):
            line[i] = (line[i] + prev[i]) & 255
    elif ftype == 3:
        for i in range(n):
            left = line[i - bpp] if i >= bpp else 0
            line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
    elif ftype == 4:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
    elif ftype != 0:
        raise InputError(f'bad PNG filter type {ftype}')
    return line


def to_rgba(line, w, ctype, palette, trns):
    if ctype == 6:
        return [tuple(line[i:i + 4]) for i in range(0, w * 4, 4)]
    if ctype == 2:
        key = struct.unpack('>HHH', trns) if trns and len(trns) == 6 else None
        return [(r, g, b, 0 if key and (r, g, b) == key else 255)
                for r, g, b in (line[i:i + 3] for i in range(0, w * 3, 3))]
    if ctype == 0:
        key = struct.unpack('>H', trns)[0] if trns and len(trns) == 2 else None
        return [(v, v, v, 0 if v == key else 255) for v in line[:w]]
    if ctype == 4:
        return [(line[i], line[i], line[i], line[i + 1]) for i in range(0, w * 2, 2)]
    alphas = trns or b''
    out = []
    for i in line[:w]:
        if i >= len(palette):
            raise InputError('palette index out of range')
        out.append(palette[i] + (alphas[i] if i < len(alphas) else 255,))
    return out


def write_png(path, w, h, rows):
    """Write rows of (r, g, b) tuples as an 8-bit RGB PNG. Writes a uniquely named temp file in the
    same folder, then renames it, so a reader never sees a half-written image and two runs never
    share a temp file."""
    raw = b''.join(b'\x00' + bytes(c for px in row for c in px) for row in rows)
    folder = os.path.dirname(path) or '.'
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, 'O_BINARY', 0)
    while True:
        tmp = os.path.join(folder, f'.pass-{secrets.token_hex(6)}.tmp')
        try:
            fd = os.open(tmp, flags, 0o666)  # the kernel applies the user's umask, as open() does
            break
        except FileExistsError:
            continue
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
                     chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def parse_bg(text):
    if text in ('auto', 'alpha'):
        return text
    t = text.lstrip('#')
    if len(t) != 6:
        raise InputError(f'--bg must be auto, alpha or #rrggbb, not {text}')
    try:
        return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        raise InputError(f'--bg must be auto, alpha or #rrggbb, not {text}')


def border(w, h, rows):
    """The pixels on all four edges of the image."""
    return [rows[0][x] for x in range(w)] + [rows[h - 1][x] for x in range(w)] + \
           [rows[y][0] for y in range(h)] + [rows[y][w - 1] for y in range(h)]


def border_color(w, h, rows):
    """The most common color on the image border, and its share of the border."""
    counts = {}
    edge = border(w, h, rows)
    for px in edge:
        counts[px[:3]] = counts.get(px[:3], 0) + 1
    color = max(counts, key=counts.get)
    return color, counts[color] / len(edge)


def mask_of(w, h, rows, bg, tol):
    """(mask rows of bools: True = character pixel, how the background was found,
    count of pixels taken as background that are near the background color but not equal to it)."""
    if bg == 'auto':
        # The whole border, not only the top and bottom rows: a character may touch both of them.
        edge = border(w, h, rows)
        bg = 'alpha' if sum(px[3] < 128 for px in edge) * 2 > len(edge) else bg
    if bg == 'alpha':
        if not any(px[3] < 128 for row in rows for px in row):
            raise InputError('--bg alpha, but the image has no transparent pixels; pass --bg #rrggbb')
        return [[px[3] >= 128 for px in row] for row in rows], 'alpha channel', 0
    if bg == 'auto':
        bg, share = border_color(w, h, rows)
        if share < 0.6:
            raise NotFound('the background is not flat (its most common border color covers only '
                           f'{share:.0%} of the border); render the character alone on transparency or on '
                           'a flat color, or pass --bg')
    mask, near = [], 0
    for row in rows:
        mrow = []
        for px in row:
            d = max(abs(px[0] - bg[0]), abs(px[1] - bg[1]), abs(px[2] - bg[2]))
            mrow.append(px[3] >= 128 and d > tol)
            near += px[3] >= 128 and NEAR_MIN <= d <= tol
        mask.append(mrow)
    return mask, 'flat color #%02x%02x%02x' % bg, near


def luma(px):
    return 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]


def group_of_luma(v):
    """The value group index of a luma: 0 dark, 1 mid, 2 light."""
    return 0 if v < DARK else 1 if v < LIGHT else 2


def group_of(px):
    """The value group index of a pixel: 0 dark, 1 mid, 2 light."""
    return group_of_luma(luma(px))


def hue_family(px):
    """The pixel's hue family name, or None when it is neutral (low chroma)."""
    if (max(px[:3]) - min(px[:3])) / 255 < CHROMA_MIN:
        return None
    hh = colorsys.rgb_to_hls(px[0] / 255, px[1] / 255, px[2] / 255)[0]
    return HUES[int(((hh * 360 + 15) % 360) // 30)]


def percentile(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


THIN = 3  # label of a dark pixel in a thin stroke (an outline or an inner line)


def mark_thin_dark(label, w, h, thin):
    """Relabel dark pixels that belong to a stroke at most `thin` px wide as THIN (in place)."""
    hrun = [[0] * w for _ in range(h)]
    for y in range(h):
        x = 0
        while x < w:
            if label[y][x] != 0:
                x += 1
                continue
            end = x
            while end < w and label[y][end] == 0:
                end += 1
            for i in range(x, end):
                hrun[y][i] = end - x
            x = end
    for x in range(w):
        y = 0
        while y < h:
            if label[y][x] != 0:
                y += 1
                continue
            end = y
            while end < h and label[end][x] == 0:
                end += 1
            if end - y <= thin:
                for i in range(y, end):
                    hrun[i][x] = 0  # thin vertically
            y = end
    for y in range(h):
        for x in range(w):
            if label[y][x] == 0 and hrun[y][x] <= thin:
                label[y][x] = THIN


def largest_region(w, h, rows, mask, area, thin):
    """(value group name, share of the character) of the biggest patch of one value group.

    Patches are 4-connected. Thin dark strokes (outlines, inner lines) are not counted in a patch,
    and they join two dark patches only when they cross between them: a dark seam line between a
    dark jacket and dark trousers joins them (the eye sees one mass), but an outline running down
    the side of a light shirt does not join dark hair to dark boots."""
    label = [[group_of(px) if m else -1 for px, m in zip(row, mrow)] for row, mrow in zip(rows, mask)]
    mark_thin_dark(label, w, h, thin)
    comp = [[-1] * w for _ in range(h)]
    sizes, groups = [], []
    for y0 in range(h):
        for x0 in range(w):
            g = label[y0][x0]
            if g < 0 or g == THIN or comp[y0][x0] >= 0:
                continue
            cid = len(sizes)
            comp[y0][x0] = cid
            stack, n = [(x0, y0)], 0
            while stack:
                x, y = stack.pop()
                n += 1
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and comp[ny][nx] < 0 and label[ny][nx] == g:
                        comp[ny][nx] = cid
                        stack.append((nx, ny))
            sizes.append(n)
            groups.append(g)
    if not sizes:  # the whole character is thin dark strokes
        return GROUPS[0], 0.0
    parent = list(range(len(sizes)))

    def root(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    def across(x, y, dx, dy):
        """The dark patch reached by walking from (x, y) through at most `thin` stroke pixels."""
        for _ in range(thin + 1):
            x, y = x + dx, y + dy
            if not (0 <= x < w and 0 <= y < h) or label[y][x] not in (0, THIN):
                return None
            if label[y][x] == 0:
                return comp[y][x]
        return None

    for y in range(h):
        for x in range(w):
            if label[y][x] != THIN:
                continue
            for dx, dy in ((1, 0), (0, 1)):  # a stroke joins the patches on its two opposite sides
                a, b = across(x, y, -dx, -dy), across(x, y, dx, dy)
                if a is not None and b is not None and root(a) != root(b):
                    parent[root(a)] = root(b)
    total = {}
    for c, n in enumerate(sizes):
        total[root(c)] = total.get(root(c), 0) + n
    best = max(total, key=total.get)
    return GROUPS[groups[best]], total[best] / area


def measure(w, h, rows, mask, head=None, near=0):
    """The measures of the character pixels (see the module docstring)."""
    ys = [y for y in range(h) if any(mask[y])]
    if not ys:
        return None
    xs = [x for x in range(w) if any(mask[y][x] for y in ys)]
    top, bottom, left, right = ys[0], ys[-1], xs[0], xs[-1]
    area, perimeter, lumas, groups, hues = 0, 0, [], [0, 0, 0], {}
    for y in range(top, bottom + 1):
        mrow, prow = mask[y], rows[y]
        for x in range(left, right + 1):
            if not mrow[x]:
                continue
            area += 1
            # An edge pixel: a 4-neighbour is background or off the image.
            if (x == 0 or not mrow[x - 1] or x == w - 1 or not mrow[x + 1] or
                    y == 0 or not mask[y - 1][x] or y == h - 1 or not mask[y + 1][x]):
                perimeter += 1
            v = luma(prow[x])
            lumas.append(v)
            groups[group_of_luma(v)] += 1
            fam = hue_family(prow[x]) or 'neutral'
            hues[fam] = hues.get(fam, 0) + 1
    lumas.sort()
    box_w, box_h = right - left + 1, bottom - top + 1
    shares = {g: n / area for g, n in zip(GROUPS, groups)}
    spread = (percentile(lumas, 0.95) - percentile(lumas, 0.05)) / 255
    hue_shares = sorted(((k, n / area) for k, n in hues.items()), key=lambda kv: -kv[1])
    # Edge pixels per sqrt(area): about 4 for a filled square; spiky or busy outlines run high.
    busyness = perimeter / (area ** 0.5)
    flags = []
    # Work on the character's box only: the rest of the image is background.
    crop_rows = [r[left:right + 1] for r in rows[top:bottom + 1]]
    crop_mask = [m[left:right + 1] for m in mask[top:bottom + 1]]
    region_g, region = largest_region(box_w, box_h, crop_rows, crop_mask, area,
                                      max(2, round(box_h * THIN_SHARE)))
    region = round(region, 3)  # one value for the measure line and the flag
    if region > PATCH_FLAG:
        flags.append(f'one connected {region_g} patch covers {region:.0%} of the character (outlines and thin '
                     'lines left out): neighbouring parts (for example a jacket, trousers and boots) may merge '
                     'into one mass; check in values.png that they touch, then separate them by value, not only '
                     'by hue or outline')
    if spread < SPREAD_FLAG:
        flags.append(f'value spread is {spread:.2f} (under {SPREAD_FLAG}): the design may read flat')
    chroma = [kv for kv in hue_shares if kv[0] != 'neutral']
    if len(chroma) >= 2 and chroma[1][1] > 0.8 * chroma[0][1] and chroma[0][1] > 0.15:
        flags.append(f'{chroma[0][0]} and {chroma[1][0]} cover nearly equal areas: '
                     'one dominant hue usually reads stronger')
    if area / (box_w * box_h) < 0.25:
        flags.append('the silhouette fills under 25% of its box: thin or scattered shapes, '
                     'check silhouette.png and thumb.png')
    if near > 2 * perimeter and near > 0.02 * area:
        flags.append(f'{near} pixels are near the background color and were counted as background: part of '
                     'the character may be missing; render on transparency or on a color the character does '
                     'not use, and check silhouette.png')
    out = {
        'box': {'left': left, 'top': top, 'width': box_w, 'height': box_h},
        'pixels': area,
        'fill_ratio': round(area / (box_w * box_h), 3),
        'edge_busyness': round(busyness, 1),
        'value_groups': {g: round(s, 3) for g, s in shares.items()},
        'value_spread': round(spread, 3),
        'largest_value_patch': {'group': region_g, 'share': round(region, 3)},
        'hues': [{'hue': k, 'share': round(s, 3)} for k, s in hue_shares[:5]],
        'flags': flags,
    }
    if head:
        head_px = head[1] - head[0] + 1
        out['head_px'] = head_px
        out['height_in_heads'] = round((bottom - head[0] + 1) / head_px, 2)
    return out


def silhouette_rows(mask):
    return [[(0, 0, 0) if m else (255, 255, 255) for m in row] for row in mask]


def value_rows(rows, mask):
    return [[GROUP_RGB[group_of(px)] if m else (255, 250, 235) for px, m in zip(row, mrow)]
            for row, mrow in zip(rows, mask)]


def thumb_rows(mask, box, size):
    """The silhouette in the box, averaged down to `size` px tall (or the box height, if smaller),
    then scaled back up (nearest) to about 480 px tall."""
    left, top, bw, bh = box['left'], box['top'], box['width'], box['height']
    th = min(size, bh)
    step = bh / th  # source pixels per thumb pixel, the same both ways
    tw = max(1, round(bw / step))
    small = []
    for ty in range(th):
        y0, y1 = top + int(ty * step), top + max(int(ty * step) + 1, int((ty + 1) * step))
        row = []
        for tx in range(tw):
            x0 = left + int(tx * step)
            x1 = min(left + bw, left + max(int(tx * step) + 1, int((tx + 1) * step)))
            cells = [mask[y][x] for y in range(y0, min(y1, top + bh)) for x in range(x0, x1)]
            row.append(255 - int(255 * sum(cells) / len(cells)))
        small.append(row)
    up = max(1, 480 // th)
    return tw * up, th * up, [[(v, v, v) for v in row for _ in range(up)] for row in small for _ in range(up)]


def ruler_rows(rows, head, bottom):
    """The render over white, with a 2-px line every head height from the top of the head
    down to one head below `bottom` (the row under the character)."""
    white = (255, 255, 255)
    out = [[px[:3] if px[3] == 255 else white if px[3] == 0 else
            tuple((c * px[3] + 255 * (255 - px[3])) // 255 for c in px[:3]) for px in row] for row in rows]
    step = head[1] - head[0] + 1
    y, n = head[0], 0
    while y <= bottom + step and y < len(out):
        color = (230, 30, 30) if n % 2 == 0 else (30, 90, 230)
        for yy in (y, y + 1):
            if yy < len(out):
                out[yy] = [color] * len(out[yy])
        y, n = y + step, n + 1
    return out


def markdown(r, files):
    vg = r['value_groups']
    lines = ['# Design passes', '',
             f"Character box: {r['box']['width']} x {r['box']['height']} px at ({r['box']['left']}, {r['box']['top']}).",
             f"Background: {r['background']}.", '']
    if 'height_in_heads' in r:
        lines.append(f"Height: {r['height_in_heads']} heads (head {r['head_px']} px).")
    lines += [f"Value groups: dark {vg['dark']:.0%}, mid {vg['mid']:.0%}, light {vg['light']:.0%}. "
              f"Value spread (5th to 95th percentile): {r['value_spread']:.2f}. "
              f"Largest connected patch of one value group: {r['largest_value_patch']['group']}, "
              f"{r['largest_value_patch']['share']:.0%} of the character.",
              'Main hues: ' + ', '.join(f"{h['hue']} {h['share']:.0%}" for h in r['hues']) + '.',
              f"Silhouette: fills {r['fill_ratio']:.0%} of its box; edge busyness {r['edge_busyness']} "
              '(about 4 for a filled square; compare versions of one design, not across designs).', '',
              '## Flags (hints for the eye check)', '']
    lines += [f'- {f}' for f in r['flags']] or ['- None.']
    lines += ['', '## Files', ''] + [f'- {f}' for f in files]
    return '\n'.join(lines)


def parse_head(text, h):
    """(TOP, BOTTOM) from 'TOP,BOTTOM', both rows inside an image h px tall, BOTTOM > TOP."""
    try:
        head = tuple(int(v) for v in text.split(','))
    except ValueError:
        head = ()
    if len(head) != 2 or not 0 <= head[0] < head[1] < h:
        raise InputError(f'--head must be TOP,BOTTOM: two pixel rows with 0 <= TOP < BOTTOM < {h} '
                         '(the image height)')
    return head


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image')
    ap.add_argument('--out', required=True, help='Folder for the pass images (created if missing).')
    ap.add_argument('--bg', default='auto', help='auto (default), alpha, or #rrggbb.')
    ap.add_argument('--tol', type=int, default=32,
                    help='Max channel difference (0-254) that still counts as background (default 32).')
    ap.add_argument('--head', help='TOP,BOTTOM: the first pixel row of the head and the last row of the chin.')
    ap.add_argument('--thumb', type=int, default=48, help='Thumbnail height in pixels (default 48).')
    ap.add_argument('--json', action='store_true', help='Print the measures as JSON.')
    a = ap.parse_args(argv)
    try:
        if not os.path.isfile(a.image):
            raise InputError(f'no such file: {a.image}')
        if a.thumb < 8:
            raise InputError('--thumb must be at least 8')
        if not 0 <= a.tol <= 254:
            raise InputError('--tol must be from 0 to 254')
        bg = parse_bg(a.bg)
        try:
            w, h, rows = read_png(a.image)
        except OSError as e:
            raise InputError(f'cannot read {a.image}: {e.strerror or e}')
        head = parse_head(a.head, h) if a.head else None
        mask, how, near = mask_of(w, h, rows, bg, a.tol)
        r = measure(w, h, rows, mask, head, near)
        if r is None:
            raise NotFound('no character found: no pixel differs from the background')
        if head and head[0] > r['box']['top'] + r['box']['height'] - 1:
            raise InputError('--head TOP is below the character')
        r['background'] = how
        os.makedirs(a.out, exist_ok=True)
        files = []

        def save(name, size_rows):
            path = os.path.join(a.out, name)
            write_png(path, *size_rows)
            files.append(path)

        save('silhouette.png', (w, h, silhouette_rows(mask)))
        save('values.png', (w, h, value_rows(rows, mask)))
        save('thumb.png', thumb_rows(mask, r['box'], a.thumb))
        stale = os.path.join(a.out, 'ruler.png')
        if head:
            save('ruler.png', (w, h, ruler_rows(rows, head, r['box']['top'] + r['box']['height'])))
        else:
            try:
                os.remove(stale)  # an old ruler from another render would mislead
            except FileNotFoundError:
                pass
    except InputError as e:
        print(e, file=sys.stderr)
        return 2
    except NotFound as e:
        print(e, file=sys.stderr)
        return 3
    except OSError as e:
        print(f'cannot write the pass images: {e}', file=sys.stderr)
        return 2
    r['files'] = files
    print(json.dumps(r, indent=2) if a.json else markdown(r, files))
    return 0


if __name__ == '__main__':
    sys.exit(main())
