"""Tests for the audit round 1 fixes of design_passes.py (one class per finding)."""
import os
import struct
import unittest
import zlib
from unittest import mock

from test_design_passes import D, NAVY, WHITE, Tmp, canvas, chunk, encode, fill

IHDR_1x1 = struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)


def png(*chunks):
    return D.PNG_SIG + b''.join(chunks) + chunk(b'IEND', b'')


class ExitCodes(Tmp):
    """Findings 1, 2 and 9: every unusable input or option exits 2, never 1 or 3."""

    def test_unusable_inputs_exit_2(self):
        opaque = self.save_rgb(canvas(10, 10), 'opaque.png')
        plain = self.save_rgb([[NAVY] * 4] * 4, 'plain.png')
        a_file = self.save_bytes(b'x', 'not-a-dir')
        cases = [
            ((self.save_bytes(png(chunk(b'IHDR', IHDR_1x1[:9])), 'short.png'),), 'IHDR chunk is truncated'),
            ((self.save_bytes(png(chunk(b'IHDR', struct.pack('>IIBBBBB', 0, 5, 8, 6, 0, 0, 0))), 'zero.png'),),
             'zero width or height'),
            ((self.save_bytes(png(chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 3, 0, 0, 0)),
                                  chunk(b'PLTE', bytes(4))), 'plte.png'),), 'whole number of colors'),
            ((opaque, '--tol', '-1'), '--tol must be'),
            ((opaque, '--tol', '255'), '--tol must be'),
            ((opaque, '--bg', 'alpha'), 'no transparent pixels'),
            ((plain, '--head=-3,2'), '--head must be'),
            ((plain, '--head', '1,4'), '--head must be'),   # BOTTOM past the 4-px image
        ]
        for args, msg in cases:
            with self.subTest(msg):
                code, _, err = self.run_cli(*args, '--out', os.path.join(self.dir, 'o'))
                self.assertEqual(code, 2, err)
                self.assertIn(msg, err)
                self.assertNotIn('Traceback', err)
        code, _, err = self.run_cli(plain, '--out', a_file, '--bg', '#ffffff')
        self.assertEqual(code, 2, err)
        self.assertIn('cannot write the pass images', err)

    def test_head_top_below_the_character(self):
        img = canvas(10, 30)
        fill(img, 2, 2, 8, 10, NAVY)
        code, _, err = self.run_cli(self.save_rgb(img), '--out', os.path.join(self.dir, 'o'), '--head', '20,25')
        self.assertEqual(code, 2, err)
        self.assertIn('below the character', err)


class Outlines(Tmp):
    """Finding 3: an outline joining two dark parts that do not touch is not a merge."""

    def test_outline_does_not_join_separate_dark_parts(self):
        img = canvas(40, 100)
        fill(img, 10, 5, 30, 25, NAVY)          # dark hair
        fill(img, 10, 25, 30, 50, (230, 200, 160))  # light shirt between
        fill(img, 10, 50, 30, 75, (120, 150, 190))  # mid trousers
        fill(img, 10, 75, 30, 95, NAVY)         # dark boots
        fill(img, 9, 5, 10, 95, NAVY)           # 1-px outline down the left side
        fill(img, 30, 5, 31, 95, NAVY)          # and the right side
        r = self.passes(self.save_rgb(img))
        self.assertLess(r['largest_value_patch']['share'], 0.35)  # 49% dark if the outlines joined them
        self.assertFalse(any('may merge' in f for f in r['flags']))

    def test_a_thin_dark_neck_between_two_dark_parts_joins_them(self):
        img = canvas(40, 100)
        fill(img, 10, 5, 30, 48, NAVY)          # dark jacket
        fill(img, 19, 48, 21, 50, NAVY)         # a 2-px dark neck where they meet
        fill(img, 10, 50, 30, 95, NAVY)         # dark trousers
        fill(img, 10, 48, 19, 50, (230, 200, 160))
        fill(img, 21, 48, 30, 50, (230, 200, 160))
        label = [[D.group_of(px) for px in row] for row in img]
        D.mark_thin_dark(label, 40, 100, 2)
        self.assertEqual(label[48][19], D.THIN)
        group, share = D.largest_region(40, 100, [[px + (255,) for px in row] for row in img],
                                        [[px != WHITE for px in row] for row in img],
                                        sum(px != WHITE for row in img for px in row), 2)
        self.assertEqual(group, 'dark')
        self.assertGreater(share, 0.9)

    def test_only_thin_strokes(self):
        img = canvas(20, 20)
        fill(img, 5, 2, 6, 18, NAVY)            # a single 1-px line
        r = self.passes(self.save_rgb(img))
        self.assertEqual(r['largest_value_patch']['share'], 0.0)

    def test_parts_that_really_touch_still_merge(self):
        img = canvas(40, 100)
        fill(img, 10, 5, 30, 95, NAVY)          # jacket, trousers and boots as one dark block
        fill(img, 14, 0, 26, 5, (230, 200, 160))
        r = self.passes(self.save_rgb(img))
        self.assertTrue(any('may merge' in f for f in r['flags']))


class NearBackground(Tmp):
    """Finding 4: a part close to the background color is warned about, not silently dropped."""

    def test_part_near_the_background_is_flagged(self):
        img = canvas(40, 80)
        fill(img, 10, 5, 30, 40, (230, 230, 230))   # a white shirt on a white background
        fill(img, 10, 40, 30, 75, NAVY)
        r = self.passes(self.save_rgb(img))
        self.assertTrue(any('near the background color' in f for f in r['flags']))

    def test_antialiased_edges_alone_are_not_flagged(self):
        img = canvas(40, 80)
        fill(img, 10, 5, 30, 75, NAVY)
        for y in range(5, 75):
            img[y][9] = (245, 245, 245)             # one soft edge pixel per row
        r = self.passes(self.save_rgb(img))
        self.assertFalse(any('near the background color' in f for f in r['flags']))


class Thumb(unittest.TestCase):
    """Finding 7: the thumbnail is exactly --thumb px tall before it is blown up."""

    def test_thumb_height_is_exact(self):
        for bh in (60, 100, 200, 500):
            with self.subTest(height=bh):
                mask = [[True] * 20 for _ in range(bh)]
                tw, th, rows = D.thumb_rows(mask, {'left': 0, 'top': 0, 'width': 20, 'height': bh}, 48)
                up = 480 // 48
                self.assertEqual(th, 48 * up)
                self.assertEqual(rows[0][0], (0, 0, 0))


class Ruler(Tmp):
    """Finding 8: the chin row counts in the head, and a stale ruler.png is removed."""

    def test_head_rows_are_inclusive(self):
        img = canvas(10, 20)
        fill(img, 2, 3, 8, 15, NAVY)                # rows 3..14
        r = self.passes(self.save_rgb(img), '--head', '3,5')  # head rows 3, 4, 5
        self.assertEqual(r['head_px'], 3)
        self.assertEqual(r['height_in_heads'], 4.0)

    def test_stale_ruler_is_removed(self):
        img = canvas(10, 20)
        fill(img, 2, 3, 8, 15, NAVY)
        path = self.save_rgb(img)
        self.passes(path, '--head', '3,5')
        ruler = os.path.join(self.dir, 'out', 'ruler.png')
        self.assertTrue(os.path.exists(ruler))
        r = self.passes(path)
        self.assertFalse(os.path.exists(ruler))
        self.assertNotIn(ruler, r['files'])

    def test_opaque_pixels_are_kept_and_transparent_ones_go_white(self):
        line = bytes(NAVY + (255,)) + bytes((0, 0, 0, 0)) * 3
        rows = D.read_png(self.save_bytes(encode([line] * 8, 4, 8, 6, 4)))[2]
        out = D.ruler_rows(rows, (6, 7), 7)
        self.assertEqual(out[1][0], NAVY)
        self.assertEqual(out[1][1], WHITE)


class Writes(Tmp):
    """Finding 10: images are written through a temp file, so none is left half-written."""

    def test_no_temp_files_are_left(self):
        img = canvas(10, 20)
        fill(img, 2, 3, 8, 15, NAVY)
        self.passes(self.save_rgb(img))
        self.assertEqual(sorted(os.listdir(os.path.join(self.dir, 'out'))),
                         ['silhouette.png', 'thumb.png', 'values.png'])


class Round2(Tmp):
    """Audit round 2 findings."""

    def figure(self, height, outline):
        """Dark hair and dark boots (25% each) joined only by dark side outlines `outline` px wide."""
        w = height // 3
        img = canvas(w + 2 * outline + 4, height + 4)
        x0, x1 = 2 + outline, 2 + outline + w
        q = height // 4
        fill(img, x0, 2, x1, 2 + q, NAVY)                      # hair
        fill(img, x0, 2 + q, x1, 2 + 2 * q, (230, 200, 160))   # light shirt
        fill(img, x0, 2 + 2 * q, x1, 2 + 3 * q, (120, 150, 190))  # mid trousers
        fill(img, x0, 2 + 3 * q, x1, 2 + height, NAVY)         # boots
        fill(img, 2, 2, x0, 2 + height, NAVY)                  # left outline
        fill(img, x1, 2, x1 + outline, 2 + height, NAVY)       # right outline
        return img

    def test_outlines_up_to_one_percent_of_the_height_do_not_merge(self):
        for height, outline in ((300, 1), (300, 3), (600, 6)):
            with self.subTest(height=height, outline=outline):
                r = self.passes(self.save_rgb(self.figure(height, outline), f'f{height}-{outline}.png'))
                self.assertLess(r['largest_value_patch']['share'], 0.35)
                self.assertFalse(any('may merge' in f for f in r['flags']))

    def test_faint_background_noise_is_not_near(self):
        img = canvas(60, 80)
        for y in range(80):
            for x in range(60):
                img[y][x] = (252 + (x + y) % 4,) * 3          # noise of up to 3 on white
        fill(img, 20, 10, 40, 70, NAVY)
        r = self.passes(self.save_rgb(img), '--bg', '#ffffff')
        self.assertFalse(any('near the background color' in f for f in r['flags']))

    def test_unreadable_input_says_read(self):
        path = self.save_rgb(canvas(4, 4))
        os.chmod(path, 0)
        self.addCleanup(os.chmod, path, 0o600)
        if os.access(path, os.R_OK):
            self.skipTest('running as a user who can read any file')
        code, _, err = self.run_cli(path, '--out', os.path.join(self.dir, 'o'))
        self.assertEqual(code, 2, err)
        self.assertIn('cannot read', err)

    def test_temp_files_are_unique_and_cleaned(self):
        out = os.path.join(self.dir, 'o')
        os.makedirs(out)
        D.write_png(os.path.join(out, 'a.png'), 1, 1, [[NAVY]])
        D.write_png(os.path.join(out, 'b.png'), 1, 1, [[NAVY]])
        self.assertEqual(sorted(os.listdir(out)), ['a.png', 'b.png'])
        # fail after the temp file is open (compress runs inside the write), so cleanup is really exercised
        with mock.patch.object(D.zlib, 'compress', side_effect=OSError('disk full')), self.assertRaises(OSError):
            D.write_png(os.path.join(out, 'c.png'), 1, 1, [[NAVY]])
        self.assertEqual(sorted(os.listdir(out)), ['a.png', 'b.png'])

    def test_pass_images_get_the_usual_file_mode(self):
        out = os.path.join(self.dir, 'o')
        os.makedirs(out)
        path = os.path.join(out, 'a.png')
        old = os.umask(0o027)
        try:
            D.write_png(path, 1, 1, [[NAVY]])
        finally:
            os.umask(old)
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o640)

    def test_import_leaves_the_umask_alone_and_needs_no_chmod(self):
        """Audit round 4: no process-wide umask change, and no fchmod (missing on old Windows,
        refused on some mounts)."""
        with open(D.__file__, encoding='utf-8') as fh:
            src = fh.read()
        self.assertNotIn('os.umask', src)
        self.assertNotIn('chmod', src)

    def test_a_failed_write_leaks_no_file_descriptor(self):
        if not os.path.isdir('/proc/self/fd'):
            self.skipTest('needs /proc/self/fd')
        out = os.path.join(self.dir, 'o')
        os.makedirs(out)
        before = len(os.listdir('/proc/self/fd'))
        opened = []
        real_open = os.open
        def spy(*a, **k):
            fd = real_open(*a, **k)
            opened.append(fd)
            return fd
        for _ in range(5):
            with mock.patch.object(D.os, 'open', spy), \
                    mock.patch.object(D.zlib, 'compress', side_effect=OSError('disk full')), \
                    self.assertRaises(OSError):
                D.write_png(os.path.join(out, 'c.png'), 1, 1, [[NAVY]])
        self.assertEqual(len(opened), 5)  # the failure came after the temp file was opened
        self.assertEqual(len(os.listdir('/proc/self/fd')), before)
        self.assertEqual(os.listdir(out), [])

    def test_measure_line_and_flag_print_the_same_share(self):
        img = canvas(40, 100)
        fill(img, 10, 5, 30, 95, NAVY)
        fill(img, 14, 0, 26, 5, (230, 200, 160))
        code, out, err = self.run_cli(self.save_rgb(img), '--out', os.path.join(self.dir, 'o'))
        self.assertEqual(code, 0, err)
        shown = out.split('Largest connected patch of one value group: dark, ')[1].split('%')[0]
        self.assertIn(f'patch covers {shown}%', out)


class AutoBackground(Tmp):
    """CR finding: --bg auto finds the alpha channel even when the character touches the top and bottom rows."""

    def test_full_height_character_on_transparency(self):
        w, h = 20, 40
        lines = []
        for y in range(h):
            line = b''
            for x in range(w):
                if 5 <= x < 15:
                    line += bytes(NAVY + (255,))
                else:
                    line += bytes(((x * 37 + y * 11) % 256, (x * 53) % 256, (y * 29) % 256, 0))  # varied RGB under alpha 0
            lines.append(line)
        r = self.passes(self.save_bytes(encode(lines, w, h, 6, 4), 'tall.png'))
        self.assertEqual(r['background'], 'alpha channel')
        self.assertEqual(r['box']['width'], 10)


class Chunk(unittest.TestCase):
    """Finding 13: one chunk() helper, with a valid CRC."""

    def test_chunk_crc(self):
        c = D.chunk(b'IEND', b'')
        self.assertEqual(c, struct.pack('>I', 0) + b'IEND' + struct.pack('>I', zlib.crc32(b'IEND')))


if __name__ == '__main__':
    unittest.main()
