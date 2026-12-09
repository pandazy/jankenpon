"""Edge cases of the round-2 code: thin-stroke marking at the image edges, joins through strokes,
the near-background flag's area floor, and rare PNG headers."""
import struct
import unittest

from test_design_passes import D, NAVY, WHITE, Tmp, canvas, chunk, fill

LIGHT = (230, 200, 160)


def region(img, thin=2):
    """largest_region of an RGB image on white."""
    w, h = len(img[0]), len(img)
    rows = [[px + (255,) for px in row] for row in img]
    mask = [[px != WHITE for px in row] for row in img]
    return D.largest_region(w, h, rows, mask, sum(map(sum, mask)), thin)


class Headers(Tmp):
    def test_empty_palette_and_zero_height(self):
        cases = {
            'whole number of colors': chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 3, 0, 0, 0)) + chunk(b'PLTE', b''),
            'zero width or height': chunk(b'IHDR', struct.pack('>IIBBBBB', 3, 0, 8, 2, 0, 0, 0)),
        }
        for msg, body in cases.items():
            with self.subTest(msg):
                with self.assertRaises(D.InputError) as cm:
                    D.read_png(self.save_bytes(D.PNG_SIG + body + chunk(b'IEND', b'')))
                self.assertIn(msg, str(cm.exception))


class MarkThin(unittest.TestCase):
    def test_strokes_touching_the_right_and_bottom_edges(self):
        # 0 = dark, 1 = mid. A 1-px dark column on the right edge, a 1-px dark row on the bottom edge,
        # and a 4x4 dark block that is not thin.
        w, h = 10, 10
        label = [[1] * w for _ in range(h)]
        for y in range(h):
            label[y][w - 1] = 0
        for x in range(w):
            label[h - 1][x] = 0
        for y in range(2, 6):
            for x in range(2, 6):
                label[y][x] = 0
        D.mark_thin_dark(label, w, h, 2)
        self.assertEqual(label[0][w - 1], D.THIN)
        self.assertEqual(label[h - 1][0], D.THIN)
        self.assertEqual(label[3][3], 0)


class Joins(unittest.TestCase):
    def test_three_dark_blocks_chained_by_two_seams(self):
        img = canvas(30, 64)
        for y0 in (2, 22, 42):
            fill(img, 5, y0, 25, y0 + 18, NAVY)          # three dark blocks, 18 rows each
        for y0 in (20, 40):
            fill(img, 5, y0, 25, y0 + 2, LIGHT)           # a light gap ...
            fill(img, 14, y0, 16, y0 + 2, NAVY)           # ... crossed by a 2x2 dark seam
        group, share = region(img)
        self.assertEqual(group, 'dark')
        self.assertGreater(share, 0.9)

    def test_stroke_at_the_image_edge_and_a_long_stroke_do_not_join(self):
        img = canvas(30, 30)
        fill(img, 0, 0, 30, 2, NAVY)                      # a 2-px dark band along the top edge
        fill(img, 0, 2, 30, 8, LIGHT)
        fill(img, 0, 8, 30, 10, NAVY)                     # a 2-px dark band, long horizontally
        fill(img, 0, 10, 30, 30, LIGHT)
        group, share = region(img)                        # only thin strokes and light: no dark patch
        self.assertEqual(group, 'light')


class NearFlagFloor(unittest.TestCase):
    def test_near_pixels_under_two_percent_of_a_big_figure_are_not_flagged(self):
        n = 420
        rows = [[NAVY + (255,)] * n for _ in range(n)]
        mask = [[True] * n for _ in range(n)]
        perimeter = 4 * n - 4
        near = 2 * perimeter + 100                       # over 2x the perimeter, under 2% of the area
        self.assertLess(near, 0.02 * n * n)
        r = D.measure(n, n, rows, mask, None, near)
        self.assertFalse(any('near the background color' in f for f in r['flags']))


class FailedWrite(Tmp):
    def test_a_failed_rename_leaves_no_temp_file_and_exits_2(self):
        import os
        img = canvas(10, 20)
        fill(img, 2, 3, 8, 15, NAVY)
        out = os.path.join(self.dir, 'out')
        os.makedirs(os.path.join(out, 'values.png', 'blocker'))   # a folder where values.png must go
        code, _, err = self.run_cli(self.save_rgb(img), '--out', out)
        self.assertEqual(code, 2, err)
        self.assertIn('cannot write the pass images', err)
        self.assertEqual(sorted(os.listdir(out)), ['silhouette.png', 'values.png'])

    def test_a_temp_name_clash_retries_with_a_new_name_and_keeps_the_other_file(self):
        import os
        from unittest import mock
        taken = os.path.join(self.dir, '.pass-aaaaaaaaaaaa.tmp')
        with open(taken, 'w') as fh:
            fh.write('other run')
        names = iter(['aaaaaaaaaaaa', 'bbbbbbbbbbbb'])
        with mock.patch.object(D.secrets, 'token_hex', lambda n: next(names)):
            D.write_png(os.path.join(self.dir, 'x.png'), 1, 1, [[(0, 0, 0)]])
        self.assertEqual(sorted(os.listdir(self.dir)), ['.pass-aaaaaaaaaaaa.tmp', 'x.png'])
        with open(taken) as fh:
            self.assertEqual(fh.read(), 'other run')
        self.assertEqual(D.read_png(os.path.join(self.dir, 'x.png'))[2], [[(0, 0, 0, 255)]])

    def test_an_open_error_other_than_a_name_clash_is_raised_not_retried(self):
        import os
        with self.assertRaises(FileNotFoundError):
            D.write_png(os.path.join(self.dir, 'missing', 'x.png'), 1, 1, [[(0, 0, 0)]])


class RulerLastRow(unittest.TestCase):
    def test_half_transparent_pixels_are_blended_over_white(self):
        out = D.ruler_rows([[(0, 0, 0, 128)] * 2 for _ in range(4)], (2, 3), 3)
        self.assertEqual(out[0][0], (127, 127, 127))

    def test_a_line_on_the_last_row_is_one_px(self):
        rows = [[WHITE + (255,)] * 4 for _ in range(9)]
        out = D.ruler_rows(rows, (2, 4), 9)               # lines at rows 2, 5 and 8; row 9 is off the image
        self.assertEqual(len(out), 9)
        self.assertEqual(out[8][0], (230, 30, 30))
        self.assertEqual(out[7][0], WHITE)
