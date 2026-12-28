#!/usr/bin/env python3
"""Check a drawn chart: an SVG file, or an HTML file with inline SVG.

Standard library only. Read-only: it writes nothing except the --json file.

  python3 -I check_chart.py chart.svg [--bg COLOR ...] [--width PX] [--min-font PX]
  python3 -I check_chart.py page.html --strict --json result.json
  python3 -I check_chart.py --palette "#0072B2,#D55E00,#009E73" [--bg COLOR ...]

It checks what can be read from the file without a layout engine. Rule ids match
the tables in references/rules.md:
  H  honest encoding  H1 bar length against data-value, H3 symbol area, H4 3-D,
                      effects and squashed circles on marks, H5 decorative images,
                      H8 dual axes, H9 interval names and intervals drawn on bars
  L  legibility       L1 smallest font, L2 text contrast, L3 real and unrotated
                      text, L4 tick format and steps
  K  color           K2 rainbow-like color scales, K4 mark contrast, K5 series
                      difference (normal and simulated color-vision deficiency),
                      K6 color count
  G  guided reading   G3 source line
  A  access           A1 accessible name, A2 long description, A3 data table,
                      A5 reduced motion
  TAG                 no tagged data marks, so mark checks were skipped
  CSS                 a color the script could not read, so its checks were skipped

Mark-level checks need the chart to tag its data marks (data-series, class="mark",
data-value, data-axis, data-role="interval"). references/script.md lists the tags.

Exit codes: 0 no FAIL (with --strict: no FAIL and no WARN), 1 otherwise, 2 bad input.
"""
import argparse
import json
import math
import re
import sys
from html.parser import HTMLParser

# ---------------------------------------------------------------- color math

NAMED = {
    'black': '#000000', 'white': '#ffffff', 'red': '#ff0000', 'green': '#008000',
    'blue': '#0000ff', 'yellow': '#ffff00', 'orange': '#ffa500', 'purple': '#800080',
    'gray': '#808080', 'grey': '#808080', 'silver': '#c0c0c0', 'maroon': '#800000',
    'navy': '#000080', 'teal': '#008080', 'olive': '#808000', 'lime': '#00ff00',
    'aqua': '#00ffff', 'cyan': '#00ffff', 'fuchsia': '#ff00ff', 'magenta': '#ff00ff',
    'darkgray': '#a9a9a9', 'darkgrey': '#a9a9a9', 'lightgray': '#d3d3d3',
    'lightgrey': '#d3d3d3', 'dimgray': '#696969', 'dimgrey': '#696969',
    'gainsboro': '#dcdcdc', 'whitesmoke': '#f5f5f5', 'steelblue': '#4682b4',
    'tomato': '#ff6347', 'crimson': '#dc143c', 'gold': '#ffd700', 'brown': '#a52a2a',
    'pink': '#ffc0cb', 'darkorange': '#ff8c00', 'darkred': '#8b0000',
    'darkgreen': '#006400', 'darkblue': '#00008b', 'slategray': '#708090',
    'slategrey': '#708090', 'lightblue': '#add8e6', 'skyblue': '#87ceeb',
}
NONE = 'none'

# Machado, Oliveira & Fernandes (2009), severity 1.0, applied to linear RGB.
MACHADO = {
    'protan': ((0.152286, 1.052583, -0.204868),
               (0.114503, 0.786281, 0.099216),
               (-0.003882, -0.048116, 1.051998)),
    'deutan': ((0.367322, 0.860646, -0.227968),
               (0.280085, 0.672501, 0.047413),
               (-0.011820, 0.042940, 0.968881)),
    'tritan': ((1.255528, -0.076749, -0.178779),
               (-0.078411, 0.930809, 0.147602),
               (0.004733, 0.691367, 0.303900)),
}


def _hsl(h, s, l):
    h = (h % 360) / 360.0
    if s == 0:
        return (l, l, l)

    def hue(p, q, t):
        t %= 1.0
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return (hue(p, q, h + 1 / 3), hue(p, q, h), hue(p, q, h - 1 / 3))


def _num(text, scale):
    """A CSS number or percentage, as a fraction of `scale`."""
    text = text.strip()
    if text.endswith('%'):
        return float(text[:-1]) / 100.0
    return float(text) / scale


def parse_color(value):
    """Return (r, g, b, alpha) with channels in 0..1, NONE, or None when unknown."""
    if value is None:
        return None
    v = value.strip().lower()
    if v in ('none', 'transparent', ''):
        return NONE
    if v in NAMED:
        v = NAMED[v]
    if v.startswith('#'):
        h = v[1:]
        if len(h) in (3, 4):
            h = ''.join(ch * 2 for ch in h)
        if len(h) not in (6, 8) or not re.fullmatch(r'[0-9a-f]+', h):
            return None
        a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
        return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)
    m = re.fullmatch(r'(rgba?|hsla?)\(([^)]*)\)', v)
    if not m:
        return None
    parts = [p for p in re.split(r'[\s,/]+', m.group(2).strip()) if p]
    try:
        alpha = _num(parts[3], 1.0) if len(parts) > 3 else 1.0
        if m.group(1).startswith('rgb'):
            r, g, b = (_num(p, 255.0) for p in parts[:3])
        else:
            r, g, b = _hsl(float(parts[0].replace('deg', '')), _num(parts[1], 100.0),
                           _num(parts[2], 100.0))
    except (ValueError, IndexError):
        return None
    clip = lambda x: min(1.0, max(0.0, x))  # noqa: E731
    return (clip(r), clip(g), clip(b), clip(alpha))


def to_hex(rgb):
    return '#' + ''.join(f'{round(c * 255):02X}' for c in rgb[:3])


def composite(fg, alpha, bg):
    """Blend an opaque-or-not color over an opaque background."""
    return tuple(f * alpha + b * (1 - alpha) for f, b in zip(fg[:3], bg[:3]))


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def encode(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def luminance(rgb):
    r, g, b = (linear(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    """WCAG 2.x contrast ratio, unrounded."""
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def simulate(rgb, kind):
    """Machado 2009 simulation at severity 1.0: sRGB in, sRGB out."""
    lin = [linear(c) for c in rgb[:3]]
    out = [sum(m * x for m, x in zip(row, lin)) for row in MACHADO[kind]]
    return tuple(encode(min(1.0, max(0.0, x))) for x in out)


def to_lab(rgb):
    r, g, b = (linear(c) for c in rgb[:3])
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def ciede2000(lab1, lab2):
    """CIEDE2000 color difference (CIE 142-2001, as in Sharma, Wu & Dalal 2005)."""
    l1, a1, b1 = lab1
    l2, a2, b2 = lab2
    cbar = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(cbar ** 7 / (cbar ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    else:
        dh = h2p - h1p
        if dh > 180:
            dh -= 360
        elif dh < -180:
            dh += 360
    dhh = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    lbar, cbarp = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hbar = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbar = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbar = (h1p + h2p + 360) / 2
    else:
        hbar = (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hbar - 30)) + 0.24 * math.cos(math.radians(2 * hbar))
         + 0.32 * math.cos(math.radians(3 * hbar + 6)) - 0.20 * math.cos(math.radians(4 * hbar - 63)))
    dtheta = 30 * math.exp(-(((hbar - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cbarp ** 7 / (cbarp ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (lbar - 50) ** 2 / math.sqrt(20 + (lbar - 50) ** 2)
    sc = 1 + 0.045 * cbarp
    sh = 1 + 0.015 * cbarp * t
    rt = -math.sin(math.radians(2 * dtheta)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * (dc / sc) * (dhh / sh))


def delta_e(a, b, kind=None):
    if kind:
        a, b = simulate(a, kind), simulate(b, kind)
    return ciede2000(to_lab(a), to_lab(b))


# ---------------------------------------------------------------- document tree

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'source', 'track', 'wbr'}
SKIP = {'defs', 'clippath', 'mask', 'symbol', 'marker', 'pattern', 'lineargradient',
        'radialgradient', 'filter', 'title', 'desc', 'metadata', 'style', 'script'}
SHAPES = {'rect', 'circle', 'ellipse', 'path', 'line', 'polyline', 'polygon', 'use', 'image'}
TEXT = {'text', 'tspan', 'textpath'}
ANIMATION = {'animate', 'animatetransform', 'animatemotion', 'set'}


IMPLIED = {
    'td': (('td', 'th'), ('tr', 'table')), 'th': (('td', 'th'), ('tr', 'table')),
    'tr': (('tr',), ('table', 'thead', 'tbody', 'tfoot')),
    'li': (('li',), ('ul', 'ol')), 'option': (('option',), ('select',)),
    'p': (('p',), ('div', 'section', 'article', 'figure', 'body', 'td', 'li')),
}


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'parent', 'text', 'line')

    def __init__(self, tag, attrs, parent, line):
        self.tag, self.attrs, self.parent, self.line = tag, attrs, parent, line
        self.children, self.text = [], ''

    def walk(self):
        stack = [self]
        while stack:
            n = stack.pop()
            yield n
            stack.extend(reversed(n.children))

    def all_text(self):
        return ' '.join(' '.join((n.text or '').split()) for n in self.walk()).strip()

    def classes(self):
        return self.attrs.get('class', '').split()

    def label(self):
        bits = [self.tag]
        if self.attrs.get('id'):
            bits.append('#' + self.attrs['id'])
        elif self.classes():
            bits.append('.' + '.'.join(self.classes()))
        text = ' '.join(self.text.split())
        if text:
            bits.append(repr(text[:30]))
        return ' '.join(bits)


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root', {}, None, 0)
        self.cur = self.root

    def _node(self, tag, attrs):
        n = Node(tag, {k: (v if v is not None else '') for k, v in attrs}, self.cur, self.getpos()[0])
        self.cur.children.append(n)
        return n

    def _close_implied(self, tag):
        """HTML lets td, th, tr, li, option and p end without an end tag."""
        closes, stops = IMPLIED.get(tag, ((), ()))
        x = self.cur
        while x is not self.root and x.tag not in stops:
            if x.tag in closes:
                self.cur = x.parent
                return
            x = x.parent

    def handle_starttag(self, tag, attrs):
        self._close_implied(tag)
        n = self._node(tag, attrs)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self._node(tag, attrs)

    def handle_endtag(self, tag):
        x = self.cur
        while x is not self.root and x.tag != tag:
            x = x.parent
        if x is not self.root:
            self.cur = x.parent

    def handle_data(self, data):
        self.cur.text += data


def parse_document(text):
    b = TreeBuilder()
    b.feed(text)
    b.close()
    return b.root


# ---------------------------------------------------------------- styles

INHERITED = ('fill', 'stroke', 'font-size', 'font-weight', 'stroke-dasharray', 'fill-opacity',
             'stroke-opacity', 'color', 'visibility')
OWN = ('opacity', 'display', 'transform', 'filter', 'transform-style', 'animation',
       'animation-name', 'transition', 'background', 'background-color')
PROPS = INHERITED + OWN
FONT_KEYWORDS = {'xx-small': 9, 'x-small': 10, 'small': 13, 'medium': 16, 'large': 18,
                 'x-large': 24, 'xx-large': 32}


def parse_declarations(text):
    out = {}
    for part in text.split(';'):
        if ':' in part:
            k, v = part.split(':', 1)
            k = k.strip()
            out[k if k.startswith('--') else k.lower()] = v.replace('!important', '').strip()
    return out


def parse_selector(sel):
    """[(combinator, tag, parts)] from the outermost element to the styled one, or None.

    Reads tag, .class, #id, :root and their compounds, joined by a space or by '>'.
    """
    steps, comb = [], ''
    for word in sel.replace('>', ' > ').split():
        if word == '>':
            if comb or not steps:
                return None
            comb = '>'
            continue
        m = re.fullmatch(r'(:root|[a-zA-Z][\w-]*)?((?:[.#][\w-]+)*)', word)
        if not m:
            return None
        steps.append((comb, (m.group(1) or '').lower(), re.findall(r'([.#])([\w-]+)', m.group(2))))
        comb = ''
    return None if comb else steps


def parse_sheet(css):
    """[(specificity, order, selector steps, declarations)], weakest first.

    Rules with a selector parse_selector cannot read are left out. So are @media and
    @container blocks, because whether they apply depends on the screen.
    """
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S).replace('<![CDATA[', '').replace(']]>', '')
    css = re.sub(r'@(?:media|container)\b[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}', '', css)
    rules = []
    for sel_text, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        decl = parse_declarations(body)
        for sel in sel_text.split(','):
            steps = parse_selector(sel)
            if not steps:
                continue
            spec = sum((10 if tag == ':root' else 1 if tag else 0) + sum(100 if k == '#' else 10 for k, _ in parts)
                       for _, tag, parts in steps)
            rules.append((spec, len(rules), steps, decl))
    rules.sort(key=lambda r: (r[0], r[1]))
    return rules


def resolve(value, lookup):
    """The value with each var() replaced, or None when a variable has no value and no fallback."""
    m = re.search(r'(?<![\w-])var\(', value)
    if not m:
        return value
    depth, end = 1, m.end()
    while end < len(value) and depth:
        depth += {'(': 1, ')': -1}.get(value[end], 0)
        end += 1
    if depth:
        return None
    name, comma, fallback = value[m.end():end - 1].partition(',')
    found = lookup(name.strip())
    if found is None and comma:
        found = resolve(fallback.strip(), lookup)
    return None if found is None else resolve(value[:m.start()] + found + value[end:], lookup)


def custom_properties(decl, inherited):
    """The CSS variables an element sees: its own (--name) over the inherited ones."""
    own = {k: v for k, v in decl.items() if k.startswith('--')}
    if not own:
        return inherited
    values, started = dict(inherited), set()

    def lookup(name):
        if name in own and name not in started:
            started.add(name)
            values[name] = None  # stays None while it is being resolved, which ends a cycle
            values[name] = resolve(own[name], lookup)
        return values.get(name)

    for name in own:
        lookup(name)
    return values


def expand_font(d):
    """Add the size and weight set through the `font` shorthand."""
    if 'font' in d and 'font-size' not in d:
        m = re.search(r'(?:^|\s)(\d*\.?\d+(?:px|pt|em|rem|%)|xx-small|x-small|small|medium|large|x-large|xx-large)'
                      r'(?:/\S+)?\s', d['font'] + ' ')
        if m:
            d['font-size'] = m.group(1)
    if 'font' in d and 'font-weight' not in d:
        m = re.search(r'(?:^|\s)(bold|bolder|lighter|[1-9]00)(?=\s)', d['font'] + ' ')
        if m:
            d['font-weight'] = m.group(1)
    return d


def font_px(value, parent):
    v = value.strip().lower()
    if v in FONT_KEYWORDS:
        return float(FONT_KEYWORDS[v])
    if v == 'smaller':
        return parent / 1.2
    if v == 'larger':
        return parent * 1.2
    m = re.fullmatch(r'(-?[\d.]+)\s*(px|pt|em|rem|%)?', v)
    if not m:
        return parent
    n, unit = float(m.group(1)), m.group(2)
    return {'pt': n * 4 / 3, 'em': n * parent, 'rem': n * 16.0, '%': n * parent / 100}.get(unit, n)


def opacity_value(v):
    try:
        return min(1.0, max(0.0, _num(v, 1.0)))
    except ValueError:
        return 1.0


class Styles:
    """Computed style per node: presentation attributes < style sheet < inline style."""

    def __init__(self, root):
        sheet = ' '.join(n.text for n in root.walk() if n.tag == 'style')
        self.rules = parse_sheet(sheet)
        self.cache = {}
        pages = [n for n in root.children if n.tag == 'html'] or root.children
        self.top = pages[0] if len(pages) == 1 else root  # what :root means

    def _matches(self, node, steps):
        comb, tag, parts = steps[-1]
        if tag == ':root':
            if node is not self.top:
                return False
        elif tag and node.tag != tag:
            return False
        for kind, name in parts:
            if kind == '#' and node.attrs.get('id') != name:
                return False
            if kind == '.' and name not in node.classes():
                return False
        if len(steps) == 1:
            return True
        node = node.parent
        while node is not None:
            if self._matches(node, steps[:-1]):
                return True
            node = None if comb == '>' else node.parent
        return False

    def declared(self, node):
        d = {k: node.attrs[k] for k in PROPS if k in node.attrs}
        for _, _, steps, decl in self.rules:
            if self._matches(node, steps):
                d.update(decl)
        d.update(parse_declarations(node.attrs.get('style', '')))
        return d

    def of(self, node):
        key = id(node)
        if key in self.cache:
            return self.cache[key]
        chain = []
        n = node.parent
        while n is not None and id(n) not in self.cache:
            chain.append(n)
            n = n.parent
        for n in reversed(chain):
            self.of(n)
        if node.parent is None:
            parent = {'fill': 'black', 'stroke': 'none', 'font-size': 16.0, 'font-weight': '400',
                      'stroke-dasharray': 'none', 'fill-opacity': '1', 'stroke-opacity': '1',
                      'color': 'black', 'visibility': 'visible', 'opacity': 1.0, 'display': 'inline',
                      'variables': {}}
        else:
            parent = self.of(node.parent)
        d = self.declared(node)
        variables = custom_properties(d, parent['variables'])
        for k, v in d.items():
            value = resolve(v, variables.get)
            if value is not None:  # an unknown variable stays as written, so check_colors can report it
                d[k] = value
        expand_font(d)
        c = {k: parent[k] for k in INHERITED}
        c['variables'] = variables
        for k in INHERITED:
            if k in d and d[k] != 'inherit':
                c[k] = font_px(d[k], parent['font-size']) if k == 'font-size' else d[k]
        c['opacity'] = parent['opacity'] * opacity_value(d.get('opacity', '1'))
        c['display'] = 'none' if parent['display'] == 'none' or d.get('display') == 'none' else 'inline'
        c['decl'] = d
        self.cache[key] = c
        return c


# ---------------------------------------------------------------- report

class Report:
    def __init__(self):
        self.items = []

    def add(self, level, rule, message, node=None):
        self.items.append({'level': level, 'rule': rule, 'message': message,
                           'line': node.line if node is not None else None})

    def count(self, level):
        return sum(1 for i in self.items if i['level'] == level)


GENERIC_NAMES = {'chart', 'graph', 'image', 'figure', 'plot', 'svg', 'untitled', 'picture',
                 'diagram', 'visualization', 'visualisation'}
INTERVAL_WORDS = re.compile(
    r'\b(SD|SE|SEM|CI|PI|HDI|IQR)\b|standard (deviation|error)|confiden|credib|predicti'
    r'|\d+\s*%\s*(interval|range|band)', re.I)
SOURCE_LINE = re.compile(r'^\s*(data\s+)?(source|sources|data)\s*[:\-–]', re.I)
NUMBER = re.compile(r'^[^\d\-−+.]*([\-−+]?(?:\d[\d,]*(?:\.(\d+))?|\.(\d+)))\s*([kmbt%]?)[^\d]*$', re.I)
NICE = (1.0, 2.0, 2.5, 5.0)


class Chart:
    """One <svg> element and the document around it."""

    def __init__(self, svg, doc, styles, bgs, width, min_font):
        self.svg, self.doc, self.styles = svg, doc, styles
        self.min_font = min_font
        self.ids = {n.attrs['id']: n for n in doc.walk() if n.attrs.get('id')}
        self.scale = self._scale(width)
        self.bgs = bgs or [self._background()]
        self.nodes = list(self._drawn(svg, False))

    # -- geometry and context
    def _viewbox(self):
        parts = re.split(r'[\s,]+', self.svg.attrs.get('viewbox', '').strip())
        try:
            vb = [float(p) for p in parts]
        except ValueError:
            return None
        return vb if len(vb) == 4 and vb[2] > 0 and vb[3] > 0 else None

    def _scale(self, width):
        vb = self._viewbox()
        if not vb:
            return 1.0
        if width:
            return width / vb[2]
        m = re.fullmatch(r'\s*([\d.]+)\s*(px|pt|in|cm|mm)?\s*', self.svg.attrs.get('width', ''))
        if not m:
            return 1.0
        px = {'pt': 4 / 3, 'in': 96.0, 'cm': 96 / 2.54, 'mm': 96 / 25.4}.get(m.group(2), 1.0)
        return float(m.group(1)) * px / vb[2]

    def _background(self):
        d = self.styles.of(self.svg)['decl']
        for key in ('background-color', 'background'):
            c = parse_color(d.get(key))
            if c and c != NONE:
                return c
        vb = self._viewbox()
        for child in self.svg.children:
            if child.tag in SKIP:
                continue
            if child.tag == 'rect':
                w, h = child.attrs.get('width', ''), child.attrs.get('height', '')
                full = w == '100%' and h == '100%'
                if not full and vb:
                    try:
                        full = float(w) >= 0.9 * vb[2] and float(h) >= 0.9 * vb[3]
                    except ValueError:
                        full = False
                c = parse_color(self.styles.of(child)['fill'])
                if full and c and c != NONE:
                    return c
            break
        return (1.0, 1.0, 1.0, 1.0)

    def _drawn(self, node, skipped):
        stack = [(c, skipped) for c in reversed(node.children)]
        while stack:
            child, skipped = stack.pop()
            inside = skipped or child.tag in SKIP
            if self.styles.of(child)['display'] == 'none':
                continue
            if not inside:
                yield child
            stack.extend((c, inside) for c in reversed(child.children))

    def _up(self, node):
        while node is not None and node is not self.svg.parent:
            yield node
            node = node.parent

    def figure(self):
        """The <figure> element that holds this chart, if any."""
        n = self.svg.parent
        while n is not None:
            if n.tag == 'figure':
                return n
            n = n.parent
        return None

    def attr_up(self, node, name):
        for n in self._up(node):
            if name in n.attrs:
                return n.attrs[name]
        return None

    def is_mark(self, node):
        if node.tag not in SHAPES:
            return False
        return any('data-series' in n.attrs or 'mark' in n.classes() for n in self._up(node))

    def paint(self, node, prop):
        """(color, alpha) of fill or stroke, or None when unpainted or unknown."""
        st = self.styles.of(node)
        value = st[prop]
        if value.strip().lower() == 'currentcolor':
            value = st['color']
        c = parse_color(value)
        if c is None or c == NONE:
            return None
        alpha = c[3] * opacity_value(st[prop + '-opacity']) * st['opacity']
        return c, alpha

    def mark_paint(self, node):
        if node.tag in ('line', 'polyline'):
            return self.paint(node, 'stroke')
        return self.paint(node, 'fill') or self.paint(node, 'stroke')

    def fill_ref(self, node):
        st = self.styles.of(node)
        for prop in ('fill', 'stroke'):
            m = re.match(r'\s*url\(\s*[\'"]?#([^)\'"]+)', st[prop])
            if m:
                return self.ids.get(m.group(1))
        return None

    # -- checks
    def run(self, rep):
        self.check_colors(rep)
        self.check_access(rep)
        self.check_text(rep)
        self.check_axes(rep)
        self.check_marks(rep)
        self.check_scales(rep)
        self.check_honesty(rep)
        self.check_source(rep)

    def check_colors(self, rep):
        """Say which colors the checks below had to skip."""
        unknown = {}
        for n in self.nodes:
            if n.tag in SHAPES or n.tag in TEXT:
                for prop in ('fill', 'stroke'):
                    v = self.styles.of(n)[prop].strip()
                    if parse_color(v) is None and not re.match(r'url\(|context-|currentcolor$', v, re.I):
                        unknown.setdefault(v, n)
        if unknown:
            names = ', '.join(list(unknown)[:3]) + (', …' if len(unknown) > 3 else '')
            rep.add('WARN', 'CSS', f'{len(unknown)} color(s) could not be read, so their contrast and color '
                    f'difference were not checked: {names}', next(iter(unknown.values())))

    def check_access(self, rep):
        svg, a = self.svg, self.svg.attrs
        name = a.get('aria-label', '').strip()
        if not name and a.get('aria-labelledby'):
            name = ' '.join(self.ids[i].all_text() for i in a['aria-labelledby'].split() if i in self.ids)
        if not name:
            title = next((c for c in svg.children if c.tag == 'title'), None)
            name = title.all_text() if title is not None else ''
        if not name:
            rep.add('FAIL', 'A1', 'no accessible name: add <title> as the first child, aria-label, '
                    'or aria-labelledby', svg)
        elif name.lower().strip(' .') in GENERIC_NAMES:
            rep.add('FAIL', 'A1', f'accessible name {name!r} is generic: say what the chart shows', svg)
        if a.get('role') not in ('img', 'graphics-document', 'figure', 'document', 'group'):
            rep.add('WARN', 'A1', 'set role="img" on the <svg> so screen readers announce its name', svg)
        desc = ' '.join(c.all_text() for c in svg.children if c.tag == 'desc')
        if a.get('aria-describedby'):
            desc += ' '.join(self.ids[i].all_text() for i in a['aria-describedby'].split() if i in self.ids)
        fig = self.figure()
        if fig is not None:
            desc += ' '.join(n.all_text() for n in fig.walk() if n.tag == 'figcaption')
        if not desc.strip():
            rep.add('WARN', 'A2', 'no long description (<desc>, aria-describedby or a <figcaption>): '
                    'state the takeaway and two or three key numbers in words', svg)
        if self.doc.tag == '#root' and any(n.tag in ('html', 'body') for n in self.doc.children):
            has_table = any(n.tag == 'table' and any(m.tag == 'th' for m in n.walk()) for n in self.doc.walk())
            has_link = any(n.tag == 'a' and re.search(r'\.(csv|json|tsv|xlsx)\b', n.attrs.get('href', ''), re.I)
                           for n in self.doc.walk())
            if not (has_table or has_link):
                rep.add('WARN', 'A3', 'no data table (<table> with <th>) or data download link on the page', svg)
        if not any(n.tag == 'text' for n in self.nodes):
            rep.add('WARN', 'L3', 'no <text> elements: labels are missing or drawn as paths', svg)
        others = [o for o in top_svgs(self.doc) if o is not self.svg]
        page = ' '.join(n.text for n in self.doc.walk() if n.tag in ('style', 'script')
                        and not any(inside(n, o) for o in others))
        own = ' '.join(n.text for n in self.svg.walk() if n.tag == 'style')
        scripts = ' '.join(n.text for n in self.doc.walk() if n.tag == 'script')
        animated = [n for n in self.svg.walk() if n.tag in ANIMATION]
        animated += [n for n in self.nodes if any(moving(k, self.styles.of(n)['decl'].get(k, ''))
                                                  for k in MOTION_PROPS)]
        declared = re.findall(r'\b(animation-name|animation|transition)\s*:\s*([^;}]*)', own)
        if '@keyframes' in own or any(moving(k, v) for k, v in declared) \
                or re.search(r'\.transition\(', scripts):
            animated.append(svg)
        if animated and 'prefers-reduced-motion' not in page:
            rep.add('FAIL', 'A5', 'motion without a prefers-reduced-motion branch', animated[0])

    def check_text(self, rep):
        for n in self.nodes:
            if n.tag not in TEXT or not n.text.strip():
                continue
            st = self.styles.of(n)
            if st['visibility'] in ('hidden', 'collapse') or st['opacity'] == 0 \
                    or opacity_value(st['fill-opacity']) == 0:
                continue
            size = st['font-size'] * self.scale
            if size < self.min_font - 1e-9:
                rep.add('FAIL', 'L1', f'{n.label()}: renders at {size:.1f}px, under {self.min_font:g}px', n)
            p = self.paint(n, 'fill')
            if not p:
                continue
            w = st['font-weight'].strip().lower()
            bold = w in ('bold', 'bolder') or (w.isdigit() and int(w) >= 700)
            large = size >= 24 or (bold and size >= 18.66)
            need = 3.0 if large else 4.5
            for bg in self.bgs:
                ratio = contrast(composite(p[0], p[1], bg), bg)
                if ratio < need:
                    rep.add('FAIL', 'L2', f'{n.label()}: text contrast {ratio:.2f}:1 on {to_hex(bg)}, '
                            f'needs {need:g}:1', n)

    def check_axes(self, rep):
        axes = [n for n in self.nodes if 'data-axis' in n.attrs]
        by_dir = {}
        for ax in axes:
            by_dir.setdefault(ax.attrs['data-axis'].strip().lower()[:1], set()).add(ax.attrs['data-axis'])
        for direction, names in sorted(by_dir.items()):
            if len(names) > 1:
                rep.add('WARN', 'H8', f'{len(names)} {direction}-axes ({", ".join(sorted(names))}): '
                        'prefer two aligned charts or an indexed chart', axes[0])
        for ax in axes:
            labels = [n for n in ax.walk() if n.tag in TEXT and n.text.strip()
                      and len(' '.join(n.text.split())) <= 12]
            for n in labels:
                m = re.search(r'rotate\(\s*(-?[\d.]+)', self.styles.of(n)['decl'].get('transform', ''))
                angle = abs(float(m.group(1))) % 180 if m else 0.0
                tick_like = NUMBER.match(' '.join(n.text.split())) is not None
                if angle and (angle != 90 or tick_like):
                    rep.add('WARN', 'L3', f'{n.label()}: rotated tick label; shorten, abbreviate or '
                            'swap the axes instead', n)
                    break
            parsed = [m for m in (NUMBER.match(' '.join(n.text.split())) for n in labels) if m]
            if self.attr_up(ax, 'data-scale') == 'log' or len(parsed) < 3 or len(parsed) < len(labels) / 2:
                continue
            nonzero = [m for m in parsed if float(m.group(1).replace(',', '').replace('−', '-')) != 0]
            decimals = {len(m.group(2) or m.group(3) or '') for m in nonzero}
            suffixes = {m.group(4).lower() for m in nonzero}
            if len(decimals) > 1 or len(suffixes) > 1:
                rep.add('WARN', 'L4', f'axis {ax.attrs["data-axis"]!r}: tick labels mix number formats', ax)
            values = sorted({float(m.group(1).replace(',', '').replace('−', '-')) for m in parsed})
            if len(values) < 3:
                continue
            steps = [b - a for a, b in zip(values, values[1:])]
            even = max(steps) - min(steps) <= 1e-9 * max(1.0, abs(max(steps)))
            mantissa = steps[0] / 10 ** math.floor(math.log10(steps[0]))
            if not even or not any(abs(mantissa - k) < 1e-6 for k in NICE):
                rep.add('WARN', 'L4', f'axis {ax.attrs["data-axis"]!r}: tick steps are not an even '
                        '1, 2, 2.5 or 5 × 10^k', ax)

    def series(self):
        """{series key: {'paint': (color, alpha), 'tags': set, 'dash': set, 'node': first mark}}"""
        out = {}
        for n in self.nodes:
            if not self.is_mark(n):
                continue
            p = self.mark_paint(n)
            if not p:
                continue
            key = self.attr_up(n, 'data-series') or '(untagged marks)'
            s = out.setdefault(key, {'colors': {}, 'tags': set(), 'dash': set(), 'node': n})
            hx = to_hex(composite(p[0], p[1], self.bgs[0]))
            s['colors'][hx] = s['colors'].get(hx, 0) + 1
            s['tags'].add(n.tag)
            s['dash'].add(self.styles.of(n)['stroke-dasharray'].strip())
            s.setdefault('paint', p)
        return out

    def check_marks(self, rep):
        marks = [n for n in self.nodes if self.is_mark(n)]
        if not marks:
            rep.add('WARN', 'TAG', 'no tagged data marks (data-series or class="mark"): mark, color '
                    'and honesty checks were skipped', self.svg)
            return
        shown = self.svg.attrs.get('data-values-shown', '').lower() == 'true'
        for n in marks:
            p = self.mark_paint(n)
            if not p or self.attr_up(n, 'data-encodes') == 'scale':
                continue
            for bg in self.bgs:
                ratio = contrast(composite(p[0], p[1], bg), bg)
                if ratio < 3.0:
                    level = 'WARN' if shown else 'FAIL'
                    rep.add(level, 'K4', f'{n.label()}: mark contrast {ratio:.2f}:1 on {to_hex(bg)}, '
                            'needs 3:1 (or show the values as text)', n)
                    break
        series = self.series()
        labeled = {self.attr_up(n, 'data-series') for n in self.nodes
                    if n.tag in TEXT and n.text.strip() and self.attr_up(n, 'data-series')}
        keys = sorted(series)
        if len(keys) > 8:
            rep.add('WARN', 'K6', f'{len(keys)} series colors: above about 8, highlight a few and '
                    'grey the rest, or use small multiples', self.svg)
        color = {k: parse_color(max(series[k]['colors'], key=series[k]['colors'].get)) for k in keys}
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                pair = f'series {a!r} and {b!r}'
                d = delta_e(color[a], color[b])
                if d < 10:
                    rep.add('FAIL', 'K5', f'{pair}: color difference ΔE00 {d:.1f}, under 10', series[a]['node'])
                    continue
                if d < 20:
                    rep.add('WARN', 'K5', f'{pair}: color difference ΔE00 {d:.1f}, under 20', series[a]['node'])
                cue = ((series[a]['tags'], series[a]['dash']) != (series[b]['tags'], series[b]['dash'])
                       or (a in labeled and b in labeled))
                for kind in ('protan', 'deutan', 'tritan'):
                    d = delta_e(color[a], color[b], kind)
                    if d >= 10:
                        continue
                    level = 'WARN' if cue or kind == 'tritan' else 'FAIL'
                    extra = '' if cue else '; add direct labels, shapes or dashes'
                    rep.add(level, 'K5', f'{pair}: ΔE00 {d:.1f} under simulated {kind}{extra}', series[a]['node'])

    def check_scales(self, rep):
        for n in self.svg.walk():
            if n.tag not in ('lineargradient', 'radialgradient'):
                continue
            stops = []
            for s in n.walk():
                if s.tag == 'stop':
                    c = parse_color(self.styles.of(s)['decl'].get('stop-color') or s.attrs.get('stop-color', 'black'))
                    if c and c != NONE:
                        stops.append(c)
            name = n.attrs.get('id', '')
            if re.search(r'jet|rainbow|hsv|turbo', name, re.I):
                rep.add('WARN', 'K2', f'color scale {name!r} is named like a rainbow map', n)
            if len(stops) < 3:
                continue
            light = [to_lab(c)[0] for c in stops]
            rising = all(b >= a - 2 for a, b in zip(light, light[1:]))
            falling = all(b <= a + 2 for a, b in zip(light, light[1:]))
            if rising or falling:
                continue
            turn = max(range(len(light)), key=lambda i: abs(light[i] - (light[0] + light[-1]) / 2))
            middle = 0.3 <= turn / (len(light) - 1) <= 0.7
            left, right = light[:turn + 1], light[turn:]
            mono = (all(b >= a - 2 for a, b in zip(left, left[1:])) and all(b <= a + 2 for a, b in zip(right, right[1:]))) \
                or (all(b <= a + 2 for a, b in zip(left, left[1:])) and all(b >= a - 2 for a, b in zip(right, right[1:])))
            if not (middle and mono and abs(light[0] - light[-1]) <= 10):
                rep.add('FAIL', 'K2', f'color scale {name!r}: lightness is not ordered (rainbow-like); '
                        'use a sequential or diverging map', n)

    def check_honesty(self, rep):
        three_d = re.compile(r'perspective|rotate[xy3]|matrix3d|preserve-3d', re.I)
        for n in [self.svg] + self.nodes:
            d = self.styles.of(n)['decl']
            transform = d.get('transform', '') + ' ' + d.get('transform-style', '')
            if three_d.search(transform):
                rep.add('FAIL', 'H4', f'{n.label()}: 3-D transform; draw flat', n)
            elif self.is_mark(n) and re.search(r'skew', transform, re.I):
                rep.add('FAIL', 'H4', f'{n.label()}: skewed mark; draw flat', n)
        log = lambda n: self.attr_up(n, 'data-scale') == 'log'  # noqa: E731
        rects, circles = [], []
        for n in self.nodes:
            if n.tag == 'image' and not self.is_mark(n):
                rep.add('WARN', 'H5', f'{n.label()}: image that is not a data mark; decoration beside data '
                        'distracts', n)
            if not self.is_mark(n):
                continue
            if any(self.styles.of(u)['decl'].get('filter', 'none').strip() != 'none' for u in self._up(n)):
                rep.add('FAIL', 'H4', f'{n.label()}: filter effect (shadow, blur or glow) on a data mark', n)
            ref = self.fill_ref(n)
            if ref is not None and ref.tag != 'pattern' and self.attr_up(n, 'data-encodes') != 'uncertainty':
                rep.add('FAIL', 'H4', f'{n.label()}: {ref.tag} paint on a data mark; use a flat color '
                        '(tag data-encodes="uncertainty" if it encodes uncertainty)', n)
            if n.tag == 'ellipse' and not same_number(n.attrs.get('rx'), n.attrs.get('ry')):
                rep.add('FAIL', 'H4', f'{n.label()}: squashed circle (tilted pie or 3-D look)', n)
            value = self.attr_up(n, 'data-value')
            if value is None or log(n):
                continue
            try:
                v = abs(float(value))
                if n.tag == 'rect':
                    rects.append((float(n.attrs.get('width', 0)), float(n.attrs.get('height', 0)), v, n))
                elif n.tag == 'circle':
                    circles.append((float(n.attrs.get('r', 0)), v, n))
            except ValueError:
                rep.add('WARN', 'H1', f'{n.label()}: data-value or size is not a number', n)
        rects = [r for r in rects if r[2] > 0]
        if len(rects) >= 2 and len({r[2] for r in rects}) >= 2:
            def even(ratios):
                return min(ratios) > 0 and max(ratios) / min(ratios) <= 1.05
            if not (even([w / v for w, _, v, _ in rects]) or even([h / v for _, h, v, _ in rects])):
                rep.add('FAIL', 'H1', 'bar lengths are not proportional to data-value: the value axis '
                        'must start at zero on a linear scale (lie factor outside 0.95–1.05)', rects[0][3])
        circles = [c for c in circles if c[1] > 0]
        if len(circles) >= 2 and len({c[1] for c in circles}) >= 2:
            area = [r * r / v for r, v, _ in circles]
            radius = [r / v for r, v, _ in circles]
            if min(area) > 0 and max(area) / min(area) <= 1.05:
                pass
            elif min(radius) > 0 and max(radius) / min(radius) <= 1.05:
                rep.add('FAIL', 'H3', 'circle radius is proportional to data-value: scale the area '
                        '(radius ∝ √value) instead', circles[0][2])
            else:
                rep.add('WARN', 'H3', 'circle area is not proportional to data-value', circles[0][2])
        intervals = [n for n in self.svg.walk() if n.attrs.get('data-role') == 'interval']
        if intervals:
            words = self.svg.all_text()
            fig = self.figure()
            if fig is not None:
                words += ' ' + fig.all_text()
            if not INTERVAL_WORDS.search(words):
                rep.add('FAIL', 'H9', 'intervals are drawn but never named: say SD, SE or a % CI/PI '
                        'in a legend, note or caption', intervals[0])
            names = {self.attr_up(n, 'data-series') for n in intervals}
            if any(n.tag == 'rect' and self.is_mark(n) and self.attr_up(n, 'data-series') in names
                   and self.attr_up(n, 'data-role') != 'interval' for n in self.nodes):
                rep.add('WARN', 'H9', 'an estimate with an interval is drawn as a bar; a dot with the '
                        'interval (or the raw data) avoids the within-the-bar bias', intervals[0])

    def check_source(self, rep):
        texts = [' '.join(n.text.split()) for n in self.svg.walk() if n.tag in TEXT]
        fig = self.figure()
        if fig is not None:
            texts += [' '.join(n.all_text().split()) for n in fig.walk() if n.tag in ('figcaption', 'p', 'small')]
        if not any(SOURCE_LINE.match(t) for t in texts):
            rep.add('WARN', 'G3', 'no source line ("Source: …") in the chart or its figure', self.svg)


MOTION_PROPS = ('animation', 'animation-name', 'transition')


def moving(prop, value):
    """Whether a CSS animation or transition declaration makes anything move."""
    v = value.strip().lower()
    if not v or v == 'none' or v.startswith('none '):
        return False
    if prop == 'animation-name':
        return True
    durations = re.findall(r'(?<![\w.])(\d*\.?\d+)(ms|s)\b', v)
    if not durations:
        return prop == 'animation'  # a transition with no duration lasts 0s
    return any(float(n) > 0 for n, _ in durations)


def inside(node, ancestor):
    """Whether `node` sits inside `ancestor`."""
    while node is not None:
        if node is ancestor:
            return True
        node = node.parent
    return False


def same_number(a, b):
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return a == b


def top_svgs(root):
    out, stack = [], list(reversed(root.children))
    while stack:
        n = stack.pop()
        if n.tag == 'svg':
            out.append(n)
        else:
            stack.extend(reversed(n.children))
    return out


# ---------------------------------------------------------------- palette mode

def check_palette(colors, bgs, rep):
    if len(colors) > 8:
        rep.add('WARN', 'K6', f'{len(colors)} colors: above about 8, readers cannot keep them apart')
    hexes = [to_hex(c) for c in colors]
    for hx, c in zip(hexes, colors):
        for bg in bgs:
            ratio = contrast(c, bg)
            if ratio < 3.0:
                rep.add('FAIL', 'K4', f'{hx}: contrast {ratio:.2f}:1 on {to_hex(bg)}, needs 3:1 for marks '
                        '(or show the values as text)')
    pairs = []
    for i in range(len(colors)):
        for j in range(i + 1, len(colors)):
            row = {'a': hexes[i], 'b': hexes[j], 'normal': round(delta_e(colors[i], colors[j]), 2)}
            for kind in MACHADO:
                row[kind] = round(delta_e(colors[i], colors[j], kind), 2)
            pairs.append(row)
            pair = f'{hexes[i]} and {hexes[j]}'
            if row['normal'] < 10:
                rep.add('FAIL', 'K5', f'{pair}: ΔE00 {row["normal"]:.1f}, under 10')
            elif row['normal'] < 20:
                rep.add('WARN', 'K5', f'{pair}: ΔE00 {row["normal"]:.1f}, under 20')
            for kind in MACHADO:
                if row['normal'] >= 10 and row[kind] < 10:
                    level = 'WARN' if kind == 'tritan' else 'FAIL'
                    rep.add(level, 'K5', f'{pair}: ΔE00 {row[kind]:.1f} under simulated {kind} '
                            '(fails unless every series also has a label, shape or dash)')
    light = sorted((round(to_lab(c)[0], 1), hx) for hx, c in zip(hexes, colors))
    gaps = [round(b[0] - a[0], 1) for a, b in zip(light, light[1:])]
    return {'pairs': pairs, 'lightness': [{'color': hx, 'L': l} for l, hx in light],
            'min_lightness_gap': min(gaps) if gaps else None}


# ---------------------------------------------------------------- main

def parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('file', nargs='?', help='SVG or HTML file to check')
    ap.add_argument('--palette', help='comma-separated colors to check instead of a file')
    ap.add_argument('--bg', action='append', default=[],
                    help='background color; repeat for each theme (default: read from the chart, else white)')
    ap.add_argument('--width', type=float, help='rendered width in px, to scale viewBox units')
    ap.add_argument('--min-font', type=float, default=11.0, help='smallest allowed rendered font size (px)')
    ap.add_argument('--strict', action='store_true', help='treat WARN as failure')
    ap.add_argument('--json', help='also write the full result as JSON to this path')
    return ap.parse_args(argv)


def colors_from(text, what):
    out = []
    for part in re.split(r',(?![^(]*\))', text):
        c = parse_color(part)
        if c is None or c == NONE:
            raise ValueError(f'{what}: {part.strip()!r} is not a color')
        out.append(c)
    return out


def main(argv=None):
    a = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        bgs = [composite(c, c[3], (1.0, 1.0, 1.0)) for c in colors_from(','.join(a.bg), '--bg')] if a.bg else []
        if a.palette:
            colors = colors_from(a.palette, '--palette')
            rep = Report()
            extra = check_palette(colors, bgs or [(1.0, 1.0, 1.0)], rep)
            charts = [{'chart': 'palette', 'items': rep.items, **extra}]
            reports = [rep]
        else:
            if not a.file:
                raise ValueError('give a file to check, or --palette')
            with open(a.file, encoding='utf-8') as fh:
                doc = parse_document(fh.read())
            svgs = top_svgs(doc)
            if not svgs:
                raise ValueError(f'{a.file}: no <svg> element found')
            styles = Styles(doc)
            charts, reports = [], []
            for i, svg in enumerate(svgs):
                rep = Report()
                Chart(svg, doc, styles, bgs, a.width, a.min_font).run(rep)
                charts.append({'chart': i, 'line': svg.line, 'items': rep.items})
                reports.append(rep)
    except (OSError, ValueError) as e:
        print(f'error: {e}', file=sys.stderr)
        return 2
    except Exception as e:  # a file the parser cannot handle is bad input, not a pass
        print(f'error: could not check the file ({type(e).__name__}: {e})', file=sys.stderr)
        return 2

    fails = sum(r.count('FAIL') for r in reports)
    warns = sum(r.count('WARN') for r in reports)
    for c in charts:
        where = 'palette' if c['chart'] == 'palette' else f'chart {c["chart"]} (line {c["line"]})'
        print(f'== {where}')
        for item in c['items']:
            line = f' line {item["line"]}' if item['line'] else ''
            print(f'{item["level"]} [{item["rule"]}]{line} {item["message"]}')
        if c['chart'] == 'palette':
            for row in c['pairs']:
                print(f'ΔE00 {row["a"]} {row["b"]}: normal {row["normal"]}, protan {row["protan"]}, '
                      f'deutan {row["deutan"]}, tritan {row["tritan"]}')
            print('lightness L*: ' + ', '.join(f'{x["color"]} {x["L"]}' for x in c['lightness']))
    failed = fails > 0 or (a.strict and warns > 0)
    print(f'{"FAILED" if failed else "OK"}: {fails} fail, {warns} warn')
    if a.json:
        try:
            with open(a.json, 'w', encoding='utf-8') as fh:
                json.dump({'file': a.file, 'fail': fails, 'warn': warns, 'charts': charts}, fh, indent=2)
        except OSError as e:
            print(f'error: cannot write --json file: {e}', file=sys.stderr)
            return 2
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
