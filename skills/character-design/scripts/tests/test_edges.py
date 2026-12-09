"""Edge cases for design_passes.py: image borders, rare PNG layouts, flags and output branches."""
import os
import random
import struct
import zlib

from test_design_passes import D, NAVY, ORANGE, WHITE, Tmp, canvas, chunk, encode, fill


class PngLayouts(Tmp):
    def test_paeth_filter_on_noisy_data(self):
        rnd = random.Random(7)
        lines = [bytes(rnd.randrange(256) for _ in range(8 * 3)) for _ in range(8)]
        _, _, rows = D.read_png(self.save_bytes(encode(lines, 8, 8, 2, 3, ftype=4)))
        self.assertEqual([bytes(c for px in row for c in px[:3]) for row in rows], lines)

    def test_gray_transparency_key(self):
        extra = chunk(b'tRNS', struct.pack('>H', 10))
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([10, 200])], 2, 1, 0, 1, extra=extra)))
        self.assertEqual([px[3] for px in rows[0]], [0, 255])

    def test_palette_without_transparency(self):
        extra = chunk(b'PLTE', bytes(WHITE + ORANGE))
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([1, 0])], 2, 1, 3, 1, extra=extra)))
        self.assertEqual(rows[0], [ORANGE + (255,), WHITE + (255,)])

    def test_palette_index_out_of_range(self):
        extra = chunk(b'PLTE', bytes(WHITE))
        with self.assertRaises(D.InputError) as cm:
            D.read_png(self.save_bytes(encode([bytes([3])], 1, 1, 3, 1, extra=extra)))
        self.assertIn('palette index out of range', str(cm.exception))

    def test_missing_iend_still_decodes(self):
        data = encode([bytes(ORANGE)], 1, 1, 2, 3)
        _, _, rows = D.read_png(self.save_bytes(data[:-12]))  # drop the IEND chunk
        self.assertEqual(rows[0][0], ORANGE + (255,))

    def test_ancillary_chunks_and_odd_trns_are_ignored(self):
        extra = chunk(b'gAMA', struct.pack('>I', 45455)) + chunk(b'tRNS', b'\x00\x01')  # 2 bytes: wrong for RGB
        _, _, rows = D.read_png(self.save_bytes(encode([bytes(ORANGE)], 1, 1, 2, 3, extra=extra)))
        self.assertEqual(rows[0][0], ORANGE + (255,))
        extra = chunk(b'tRNS', b'\x00\x00\x00\x00\x00\x00')  # 6 bytes: wrong for gray
        _, _, rows = D.read_png(self.save_bytes(encode([bytes([0])], 1, 1, 0, 1, extra=extra)))
        self.assertEqual(rows[0][0], (0, 0, 0, 255))

    def test_signature_only(self):
        with self.assertRaises(D.InputError) as cm:
            D.read_png(self.save_bytes(D.PNG_SIG))
        self.assertIn('no IHDR', str(cm.exception))

    def test_interlaced_and_unknown_color_types_are_rejected(self):
        for ihdr in ((1, 1, 8, 6, 0, 0, 1), (1, 1, 8, 5, 0, 0, 0)):
            with self.subTest(ihdr=ihdr):
                data = (D.PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', *ihdr)) +
                        chunk(b'IDAT', zlib.compress(b'\x00' + bytes(4))) + chunk(b'IEND', b''))
                with self.assertRaises(D.InputError) as cm:
                    D.read_png(self.save_bytes(data))
                self.assertIn('unsupported PNG', str(cm.exception))


class Borders(Tmp):
    def test_character_touching_every_image_edge(self):
        # Flat green frame of 1 px on the left and top only, so the character touches the right and
        # bottom edges; with --bg the background need not dominate the border.
        img = canvas(10, 10, ORANGE)
        fill(img, 0, 0, 10, 1, (10, 200, 10))
        fill(img, 0, 0, 1, 10, (10, 200, 10))
        r = self.passes(self.save_rgb(img), '--bg', '#0ac80a')
        self.assertEqual(r['box'], {'left': 1, 'top': 1, 'width': 9, 'height': 9})
        self.assertEqual(r['pixels'], 81)
        self.assertEqual(r['largest_value_patch'], {'group': 'mid', 'share': 1.0})

    def test_transparent_pixels_inside_a_flat_color_frame_are_background(self):
        # Opaque white border (so auto picks the flat color), one transparent pixel and one orange pixel.
        line = bytes(WHITE + (255,)) * 4
        mid = bytes(WHITE + (255,)) + bytes(ORANGE + (0,)) + bytes(ORANGE + (255,)) + bytes(WHITE + (255,))
        r = self.passes(self.save_bytes(encode([line, mid, line], 4, 3, 6, 4)))
        self.assertEqual(r['background'], 'flat color #ffffff')
        self.assertEqual(r['pixels'], 1)
        self.assertEqual(r['box']['left'], 2)

    def test_whole_image_is_the_character(self):
        img = canvas(6, 4, ORANGE)
        r = self.passes(self.save_rgb(img), '--bg', '#000000')
        self.assertEqual(r['box'], {'left': 0, 'top': 0, 'width': 6, 'height': 4})
        self.assertEqual(r['fill_ratio'], 1.0)


class FlagsAndOutput(Tmp):
    def test_thin_scattered_shapes_are_flagged(self):
        img = canvas(40, 40)
        for i in range(40):
            img[i][i] = NAVY
        r = self.passes(self.save_rgb(img))
        self.assertTrue(any('under 25% of its box' in f for f in r['flags']))

    def test_clean_design_has_no_flags_and_markdown_says_none(self):
        img = canvas(40, 40)
        # Four bands of 9 rows (about 26% each), so no connected value patch passes 35%.
        fill(img, 10, 3, 30, 12, (200, 200, 200))   # light
        fill(img, 10, 12, 30, 21, ORANGE)           # mid, the one main hue
        fill(img, 10, 21, 30, 30, NAVY)             # dark
        fill(img, 10, 28, 30, 30, (40, 60, 160))    # small blue inside the dark band
        fill(img, 10, 30, 30, 39, (200, 200, 200))  # light again, apart from the first light band
        path = self.save_rgb(img)
        r = self.passes(path)
        self.assertEqual(r['flags'], [])
        self.assertGreater(r['value_groups']['light'], 0)
        code, out, err = self.run_cli(path, '--out', os.path.join(self.dir, 'md'))
        self.assertEqual(code, 0, err)
        self.assertIn('- None.', out)
        self.assertNotIn('Height:', out)

    def test_two_small_equal_hues_are_not_flagged(self):
        img = canvas(40, 40)
        fill(img, 10, 5, 30, 35, NAVY)                    # neutral dark body
        fill(img, 10, 35, 20, 37, (230, 30, 30))          # small red
        fill(img, 20, 35, 30, 37, (30, 30, 230))          # equally small blue
        r = self.passes(self.save_rgb(img))
        self.assertFalse(any('nearly equal areas' in f for f in r['flags']))

    def test_ruler_stops_one_head_below_the_figure(self):
        img = canvas(20, 60)
        fill(img, 5, 2, 15, 20, NAVY)
        self.passes(self.save_rgb(img), '--head', '2,6')  # rows 2..6: a 5-px head
        _, _, rows = D.read_png(os.path.join(self.dir, 'out', 'ruler.png'))
        lines = [y for y in range(60) if rows[y][0][:3] != WHITE]
        self.assertEqual(lines, [2, 3, 7, 8, 12, 13, 17, 18, 22, 23])  # last line at 22: bottom 20 + one head

    def test_ruler_lines_stop_at_the_image_edges(self):
        img = canvas(20, 30)
        fill(img, 5, 2, 15, 29, NAVY)
        path = self.save_rgb(img)
        self.passes(path, '--head', '0,9')            # a 10-px head; the line after row 20 is past the image
        w, h, rows = D.read_png(os.path.join(self.dir, 'out', 'ruler.png'))
        self.assertEqual((w, h), (20, 30))
        self.assertEqual(rows[10][0][:3], (30, 90, 230))  # second line, blue
        self.assertEqual(rows[20][0][:3], (230, 30, 30))  # third line, red
        self.assertEqual(rows[29][0][:3], WHITE)

    def test_thumb_of_a_small_figure_keeps_its_aspect(self):
        mask = [[True] * 4 for _ in range(8)]
        tw, th, rows = D.thumb_rows(mask, {'left': 0, 'top': 0, 'width': 4, 'height': 8}, 48)
        self.assertEqual((tw, th), (240, 480))
        self.assertEqual(rows[0][0], (0, 0, 0))
