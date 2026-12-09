"""Tests for design_passes.py. Run: python3 -I -B -m unittest discover -s <scripts>/tests -t <scripts>/tests"""
import importlib.util
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('design_passes', os.path.join(SCRIPTS, 'design_passes.py'))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)

WHITE, NAVY, ORANGE, GRAY = (255, 255, 255), (30, 40, 58), (250, 140, 20), (140, 140, 140)


chunk = D.chunk


def encode(lines, w, h, ctype, bpp, ftype=0, depth=8, extra=b''):
    """A PNG from raw scanlines (bytes each), every line with filter ftype."""
    raw, prev = b'', bytes(len(lines[0]))
    for line in lines:
        out = bytearray()
        for i, x in enumerate(line):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 0:
                pred = 0
            elif ftype == 1:
                pred = a
            elif ftype == 2:
                pred = b
            elif ftype == 3:
                pred = (a + b) >> 1
            else:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else b if pb <= pc else c
            out.append((x - pred) & 255)
        raw += bytes([ftype]) + bytes(out)
        prev = line
    return (D.PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, depth, ctype, 0, 0, 0)) + extra +
            chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def canvas(w, h, bg=WHITE):
    return [[bg] * w for _ in range(h)]


def fill(img, x0, y0, x1, y1, color):
    for y in range(y0, y1):
        for x in range(x0, x1):
            img[y][x] = color


class Tmp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='cd-test-')
        self.addCleanup(shutil.rmtree, self.dir, True)

    def save_rgb(self, img, name='in.png'):
        path = os.path.join(self.dir, name)
        D.write_png(path, len(img[0]), len(img), img)
        return path

    def save_bytes(self, data, name='in.png'):
        path = os.path.join(self.dir, name)
        with open(path, 'wb') as fh:
            fh.write(data)
        return path

    def run_cli(self, *args):
        p = subprocess.run([sys.executable, '-I', '-B', os.path.join(SCRIPTS, 'design_passes.py'), *args],
                           capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr

    def passes(self, path, *args):
        code, out, err = self.run_cli(path, '--out', os.path.join(self.dir, 'out'), '--json', *args)
        self.assertEqual(code, 0, err)
        return json.loads(out)


class ReadPng(Tmp):
    def test_round_trip_rgb(self):
        img = canvas(5, 3)
        img[1][2] = ORANGE
        w, h, rows = D.read_png(self.save_rgb(img))
        self.assertEqual((w, h), (5, 3))
        self.assertEqual(rows[1][2], ORANGE + (255,))
        self.assertEqual(rows[0][0], WHITE + (255,))

    def test_every_filter_type_decodes(self):
        lines = [bytes((x * 37 + y * 91 + c * 13) & 255 for x in range(6) for c in range(4)) for y in range(5)]
        for ftype in range(5):
            with self.subTest(filter=ftype):
                _, _, rows = D.read_png(self.save_bytes(encode(lines, 6, 5, 6, 4, ftype)))
                self.assertEqual([bytes(c for px in row for c in px) for row in rows], lines)

    def test_gray_gray_alpha_and_palette(self):
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([10, 200])], 2, 1, 0, 1)))
        self.assertEqual(rows[0], [(10, 10, 10, 255), (200, 200, 200, 255)])
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([10, 0, 200, 255])], 2, 1, 4, 2)))
        self.assertEqual(rows[0], [(10, 10, 10, 0), (200, 200, 200, 255)])
        extra = chunk(b'PLTE', bytes(WHITE + ORANGE)) + chunk(b'tRNS', bytes([0]))
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([0, 1])], 2, 1, 3, 1, extra=extra)))
        self.assertEqual(rows[0], [WHITE + (0,), ORANGE + (255,)])

    def test_rgb_transparency_key(self):
        extra = chunk(b'tRNS', struct.pack('>HHH', 255, 255, 255))
        _, _, rows = D.read_png(self.save_bytes(encode([bytes(WHITE + ORANGE)], 2, 1, 2, 3, extra=extra)))
        self.assertEqual([px[3] for px in rows[0]], [0, 255])

    def test_unreadable_inputs(self):
        cases = {
            'not a PNG': b'hello',
            'unsupported PNG': encode([bytes(4)], 1, 1, 6, 4, depth=16),
            'bad PNG filter': D.PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(b'\x09' + bytes(4))) + chunk(b'IEND', b''),
            'shorter than': D.PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', 4, 4, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(b'\x00')) + chunk(b'IEND', b''),
            'no PLTE': encode([bytes([0])], 1, 1, 3, 1),
            'no IHDR': D.PNG_SIG + chunk(b'IEND', b''),
            'corrupt': D.PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', b'garbage') + chunk(b'IEND', b''),
        }
        for want, data in cases.items():
            with self.subTest(want):
                with self.assertRaises(D.InputError) as cm:
                    D.read_png(self.save_bytes(data))
                self.assertIn(want, str(cm.exception))


class Measures(Tmp):
    def figure(self, legs=NAVY):
        """A 40x100 stick figure on white: a gray head, a navy body, and legs."""
        img = canvas(60, 120)
        fill(img, 22, 10, 38, 26, GRAY)    # head, 16 px
        fill(img, 18, 26, 42, 66, NAVY)    # torso
        fill(img, 20, 66, 40, 110, legs)   # legs
        return img

    def test_merged_dark_masses_are_flagged(self):
        r = self.passes(self.save_rgb(self.figure()))
        self.assertEqual(r['background'], 'flat color #ffffff')
        self.assertEqual(r['box'], {'left': 18, 'top': 10, 'width': 24, 'height': 100})
        self.assertEqual(r['largest_value_patch']['group'], 'dark')
        self.assertGreater(r['largest_value_patch']['share'], 0.35)
        self.assertTrue(any('merge into one mass' in f for f in r['flags']))

    def test_value_separated_masses_are_not_flagged(self):
        img = canvas(60, 120)
        fill(img, 22, 10, 38, 26, GRAY)                 # head
        fill(img, 18, 26, 42, 46, NAVY)                 # short torso, 30% of the figure
        fill(img, 18, 46, 26, 100, (120, 150, 190))    # two mid-value legs with a gap
        fill(img, 34, 46, 42, 100, (120, 150, 190))
        r = self.passes(self.save_rgb(img))
        self.assertLess(r['largest_value_patch']['share'], 0.35)
        self.assertFalse(any('merge into one mass' in f for f in r['flags']))

    def test_navy_is_neutral_and_orange_is_a_hue(self):
        self.assertIsNone(D.hue_family(NAVY))
        self.assertEqual(D.hue_family(ORANGE), 'orange')
        self.assertEqual(D.hue_family((230, 20, 30)), 'red')
        self.assertEqual(D.hue_family((240, 20, 60)), 'red')  # hue 350 wraps into red

    def test_equal_hues_and_flat_values_are_flagged(self):
        img = canvas(60, 60)
        fill(img, 10, 10, 30, 50, (200, 120, 120))
        fill(img, 30, 10, 50, 50, (120, 120, 200))
        r = self.passes(self.save_rgb(img))
        self.assertTrue(any('nearly equal areas' in f for f in r['flags']))
        self.assertTrue(any('value spread' in f for f in r['flags']))

    def test_head_heights_and_ruler(self):
        r = self.passes(self.save_rgb(self.figure()), '--head', '10,25')
        self.assertEqual(r['head_px'], 16)
        self.assertEqual(r['height_in_heads'], 6.25)
        self.assertTrue(os.path.isfile(os.path.join(self.dir, 'out', 'ruler.png')))

    def test_pass_images_are_written_and_readable(self):
        r = self.passes(self.save_rgb(self.figure()))
        names = sorted(os.path.basename(f) for f in r['files'])
        self.assertEqual(names, ['silhouette.png', 'thumb.png', 'values.png'])
        _, _, sil = D.read_png(os.path.join(self.dir, 'out', 'silhouette.png'))
        self.assertEqual(sil[50][30][:3], (0, 0, 0))
        self.assertEqual(sil[0][0][:3], WHITE)
        tw, th, _ = D.read_png(os.path.join(self.dir, 'out', 'thumb.png'))
        self.assertGreater(th, 400)

    def test_transparent_background(self):
        lines = [bytes((0, 0, 0, 0) * 4 + NAVY + (255,) * 1 + (0, 0, 0, 0) * 3) for _ in range(6)]
        r = self.passes(self.save_bytes(encode(lines, 8, 6, 6, 4)))
        self.assertEqual(r['background'], 'alpha channel')
        self.assertEqual(r['box']['width'], 1)
        self.assertEqual(r['pixels'], 6)

    def test_explicit_background_color(self):
        img = canvas(20, 20, (10, 200, 10))
        fill(img, 5, 5, 15, 15, ORANGE)
        r = self.passes(self.save_rgb(img), '--bg', '#0ac80a')
        self.assertEqual(r['pixels'], 100)

    def test_markdown_output(self):
        code, out, err = self.run_cli(self.save_rgb(self.figure()), '--out', os.path.join(self.dir, 'o'),
                                      '--head', '10,25')
        self.assertEqual(code, 0, err)
        self.assertIn('Height: 6.25 heads', out)
        self.assertIn('merge into one mass', out)


class Cli(Tmp):
    def test_exit_codes(self):
        good = self.save_rgb(canvas(10, 10))
        out = os.path.join(self.dir, 'o')
        gradient = [[(x * 20, 0, 255 - x * 20) for x in range(12)] for _ in range(12)]
        cases = [
            ((os.path.join(self.dir, 'missing.png'), '--out', out), 2, 'no such file'),
            ((self.save_bytes(b'nope', 'bad.png'), '--out', out), 2, 'not a PNG'),
            ((good, '--out', out, '--head', '5'), 2, '--head must be'),
            ((good, '--out', out, '--head', '9,3'), 2, '--head must be'),
            ((good, '--out', out, '--head', 'a,b'), 2, '--head must be'),
            ((good, '--out', out, '--bg', 'red'), 2, '--bg must be'),
            ((good, '--out', out, '--bg', '#zzzzzz'), 2, '--bg must be'),
            ((good, '--out', out, '--thumb', '2'), 2, '--thumb must be'),
            ((good, '--out', out), 3, 'no character found'),
            ((self.save_rgb(gradient, 'g.png'), '--out', out), 3, 'not flat'),
        ]
        for args, want_code, want_msg in cases:
            with self.subTest(want_msg):
                code, _, err = self.run_cli(*args)
                self.assertEqual(code, want_code, err)
                self.assertIn(want_msg, err)


if __name__ == '__main__':
    unittest.main()
