"""Tests for check_chart.py. Standard library only."""
import json
import os
import unittest

from helpers import TempDir, load, run

cc = load('check_chart')

# Sharma, Wu & Dalal (2005) CIEDE2000 reference pairs: L1 a1 b1 L2 a2 b2 dE00.
SHARMA = """
50.0000 2.6772 -79.7751 50.0000 0.0000 -82.7485 2.0425
50.0000 3.1571 -77.2803 50.0000 0.0000 -82.7485 2.8615
50.0000 2.8361 -74.0200 50.0000 0.0000 -82.7485 3.4412
50.0000 -1.3802 -84.2814 50.0000 0.0000 -82.7485 1.0000
50.0000 -1.1848 -84.8006 50.0000 0.0000 -82.7485 1.0000
50.0000 -0.9009 -85.5211 50.0000 0.0000 -82.7485 1.0000
50.0000 0.0000 0.0000 50.0000 -1.0000 2.0000 2.3669
50.0000 -1.0000 2.0000 50.0000 0.0000 0.0000 2.3669
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0009 7.1792
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0010 7.1792
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0011 7.2195
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0012 7.2195
50.0000 -0.0010 2.4900 50.0000 0.0009 -2.4900 4.8045
50.0000 -0.0010 2.4900 50.0000 0.0010 -2.4900 4.8045
50.0000 -0.0010 2.4900 50.0000 0.0011 -2.4900 4.7461
50.0000 2.5000 0.0000 50.0000 0.0000 -2.5000 4.3065
50.0000 2.5000 0.0000 73.0000 25.0000 -18.0000 27.1492
50.0000 2.5000 0.0000 61.0000 -5.0000 29.0000 22.8977
50.0000 2.5000 0.0000 56.0000 -27.0000 -3.0000 31.9030
50.0000 2.5000 0.0000 58.0000 24.0000 15.0000 19.4535
50.0000 2.5000 0.0000 50.0000 3.1736 0.5854 1.0000
50.0000 2.5000 0.0000 50.0000 3.2972 0.0000 1.0000
50.0000 2.5000 0.0000 50.0000 1.8634 0.5757 1.0000
50.0000 2.5000 0.0000 50.0000 3.2592 0.3350 1.0000
60.2574 -34.0099 36.2677 60.4626 -34.1751 39.4387 1.2644
63.0109 -31.0961 -5.8663 62.8187 -29.7946 -4.0864 1.2630
61.2901 3.7196 -5.3901 61.4292 2.2480 -4.9620 1.8731
35.0831 -44.1164 3.7933 35.0232 -40.0716 1.5901 1.8645
22.7233 20.0904 -46.6940 23.0331 14.9730 -42.5619 2.0373
36.4612 47.8580 18.3852 36.2715 50.5065 21.2231 1.4146
90.8027 -2.0831 1.4410 91.1528 -1.6435 0.0447 1.4441
90.9257 -0.5406 -0.9208 88.6381 -0.8985 -0.7239 1.5381
6.7747 -0.2908 -2.4247 5.8714 -0.0985 -2.2286 0.6377
2.0776 0.0795 -1.1350 0.9033 -0.0636 -0.5514 0.9082
"""

OKABE_ITO = '#E69F00,#56B4E9,#009E73,#F0E442,#0072B2,#D55E00,#CC79A7'
# The default 10-color cycle of matplotlib (BSD-licensed); its orange and green collide under protan vision.
TAB10 = '#1f77b4,#ff7f0e,#2ca02c,#d62728,#9467bd,#8c564b,#e377c2,#7f7f7f,#bcbd22,#17becf'

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" role="img" aria-describedby="d">'
        '<title>Sales doubled from 2021 to 2024</title><desc id="d">Sales rose from 20 to 40.</desc>'
        '<text x="0" y="290" font-size="12">Source: test data</text>')


def svg(body, head=HEAD):
    return head + body + '</svg>'


def items(text, bgs=None, width=None, min_font=11.0):
    doc = cc.parse_document(text)
    styles = cc.Styles(doc)
    rep = cc.Report()
    for s in cc.top_svgs(doc):
        cc.Chart(s, doc, styles, bgs or [], width, min_font).run(rep)
    return rep.items


def rules(text, **kw):
    return {(i['level'], i['rule']) for i in items(text, **kw)}


def messages(text, rule, **kw):
    return [i['message'] for i in items(text, **kw) if i['rule'] == rule]


class Colors(unittest.TestCase):
    def test_hex_forms(self):
        self.assertEqual(cc.parse_color('#fff'), (1.0, 1.0, 1.0, 1.0))
        self.assertEqual(cc.parse_color('#0000'), (0.0, 0.0, 0.0, 0.0))
        self.assertEqual(cc.parse_color('#FF000080')[3], 128 / 255)
        self.assertIsNone(cc.parse_color('#12345'))
        self.assertIsNone(cc.parse_color('#ggg'))

    def test_names_and_none(self):
        self.assertEqual(cc.parse_color('White'), (1.0, 1.0, 1.0, 1.0))
        for v in ('none', 'transparent', ''):
            self.assertEqual(cc.parse_color(v), cc.NONE)
        self.assertIsNone(cc.parse_color(None))
        self.assertIsNone(cc.parse_color('papayawhip'))
        self.assertIsNone(cc.parse_color('url(#g)'))

    def test_functions(self):
        self.assertEqual(cc.parse_color('rgb(255, 0, 0)'), (1.0, 0.0, 0.0, 1.0))
        self.assertEqual(cc.parse_color('rgba(0 0 255 / 50%)'), (0.0, 0.0, 1.0, 0.5))
        self.assertEqual(cc.parse_color('rgb(300, -5, 0)')[:2], (1.0, 0.0))
        self.assertIsNone(cc.parse_color('rgb(1, 2)'))
        self.assertIsNone(cc.parse_color('rgb(a, b, c)'))
        grey = cc.parse_color('hsl(0, 0%, 50%)')
        self.assertEqual(grey[:3], (0.5, 0.5, 0.5))
        for h, want in ((0, '#FF0000'), (120, '#00FF00'), (240, '#0000FF'), (60, '#FFFF00'),
                        (300, '#FF00FF'), (180, '#00FFFF')):
            self.assertEqual(cc.to_hex(cc.parse_color(f'hsl({h}deg, 100%, 50%)')), want)
        self.assertEqual(cc.to_hex(cc.parse_color('hsla(0, 100%, 75%, 1)')), '#FF8080')

    def test_contrast_and_transfer(self):
        white, black = (1, 1, 1), (0, 0, 0)
        self.assertAlmostEqual(cc.contrast(white, black), 21.0)
        self.assertAlmostEqual(cc.contrast(black, white), 21.0)
        for x in (0.0, 0.02, 0.5, 1.0):
            self.assertAlmostEqual(cc.encode(cc.linear(x)), x, places=9)
        self.assertEqual(cc.composite((0, 0, 0), 0.5, (1, 1, 1)), (0.5, 0.5, 0.5))

    def test_ciede2000_reference_data(self):
        rows = [list(map(float, r.split())) for r in SHARMA.strip().splitlines()]
        self.assertEqual(len(rows), 34)
        for r in rows:
            self.assertAlmostEqual(cc.ciede2000(r[0:3], r[3:6]), r[6], places=4, msg=r)
            self.assertAlmostEqual(cc.ciede2000(r[3:6], r[0:3]), r[6], places=4, msg=r)

    def test_lab_and_simulation(self):
        self.assertAlmostEqual(cc.to_lab((1, 1, 1))[0], 100.0, places=3)
        self.assertAlmostEqual(cc.to_lab((0, 0, 0))[0], 0.0, places=6)
        for kind in cc.MACHADO:
            self.assertEqual(cc.simulate((0, 0, 0), kind), (0.0, 0.0, 0.0))
        red, green = cc.parse_color('#ff7f0e'), cc.parse_color('#2ca02c')
        self.assertGreater(cc.delta_e(red, green), 40)
        self.assertLess(cc.delta_e(red, green, 'protan'), 2)
        self.assertEqual(cc.delta_e(red, red), 0.0)


class Tree(unittest.TestCase):
    def test_void_tags_stray_end_tags_and_self_closing(self):
        root = cc.parse_document('<p>a<br>b</span>c<img src="x"><rect/><i>d</i></p>')
        p = root.children[0]
        self.assertEqual([c.tag for c in p.children], ['br', 'img', 'rect', 'i'])
        self.assertEqual(p.text, 'abc')
        self.assertEqual(p.children[3].all_text(), 'd')

    def test_label_and_nested_svgs(self):
        root = cc.parse_document('<div><svg id="a"><svg></svg><text class="t u">hello</text></svg><svg></svg></div>')
        tops = cc.top_svgs(root)
        self.assertEqual(len(tops), 2)
        self.assertEqual(tops[0].label(), 'svg #a')
        self.assertEqual(tops[0].children[1].label(), "text .t.u 'hello'")

    def test_same_number(self):
        self.assertTrue(cc.same_number('10', '10.0'))
        self.assertFalse(cc.same_number('10', '11'))
        self.assertTrue(cc.same_number(None, None))
        self.assertFalse(cc.same_number('a', None))


class StylesTest(unittest.TestCase):
    def test_sheet_parsing(self):
        rules = cc.parse_sheet('/* c */ <![CDATA[ text, .a, #b, rect.c.d { fill: red !important } '
                               'g > text { fill: blue } @media (prefers-color-scheme: dark) { .a { fill: #eee } } ]]>')
        self.assertEqual([(r[0], r[2]) for r in rules],
                         [(1, [('', 'text', [])]), (2, [('', 'g', []), ('>', 'text', [])]),
                          (10, [('', '', [('.', 'a')])]), (21, [('', 'rect', [('.', 'c'), ('.', 'd')])]),
                          (100, [('', '', [('#', 'b')])])])
        self.assertEqual(rules[0][3], {'fill': 'red'})

    def test_cascade_and_inheritance(self):
        doc = cc.parse_document(
            '<svg><style>text { fill: #111 } .k { fill: #222 } #i { fill: #333 }</style>'
            '<g fill="#999" font-size="20px" opacity="0.5" style="opacity: 50%">'
            '<text id="i" class="k" fill="#444">a</text><text class="k" style="fill: #555">b</text>'
            '<text fill="inherit">c</text><rect/><g display="none"><rect/></g></g></svg>')
        st = cc.Styles(doc)
        texts = [n for n in doc.walk() if n.tag == 'text']
        self.assertEqual([st.of(t)['fill'] for t in texts], ['#333', '#555', '#111'])
        rect = [n for n in doc.walk() if n.tag == 'rect']
        self.assertEqual(st.of(rect[0])['fill'], '#999')
        self.assertEqual(st.of(rect[0])['font-size'], 20.0)
        self.assertAlmostEqual(st.of(rect[0])['opacity'], 0.5)
        self.assertEqual(st.of(rect[1])['display'], 'none')
        self.assertIs(st.of(rect[0]), st.of(rect[0]))

    def fills(self, css, body):
        doc = cc.parse_document(f'<svg><style>{css}</style>{body}</svg>')
        st = cc.Styles(doc)
        return [st.of(n)['fill'] for n in doc.walk() if n.tag == 'rect']

    def test_descendant_and_child_selectors(self):
        body = '<g class="a"><g class="b"><rect class="k"/></g><rect class="k"/></g><rect class="k"/>'
        self.assertEqual(self.fills('.a .k { fill: red }', body), ['red', 'red', 'black'])
        self.assertEqual(self.fills('.a > .k { fill: red }', body), ['black', 'red', 'black'])
        self.assertEqual(self.fills('.a>.b>.k { fill: red }', body), ['red', 'black', 'black'])
        self.assertEqual(self.fills('.a .k { fill: red } .k { fill: blue }', body), ['red', 'red', 'blue'])
        # The nearest .n is not a child of .m, but an outer one is.
        nested = '<g class="m"><g class="n"><g><g class="n"><rect/></g></g></g></g>'
        self.assertEqual(self.fills('.m > .n rect { fill: red }', nested), ['red'])
        for unsupported in ('.a + .k', '.a ~ .k', '.a[x] .k', '.a:hover .k', '> .k', '.a >', '*'):
            self.assertEqual(self.fills(unsupported + ' { fill: red }', body), ['black'] * 3, unsupported)

    def test_condition_blocks_are_dropped(self):
        for at in ('@media (prefers-color-scheme: dark)', '@container (max-width: 400px)'):
            self.assertEqual(self.fills(at + ' { .a { fill: red } rect { fill: red } }', '<rect/>'), ['black'], at)

    def test_css_variables(self):
        rect = '<g class="a"><rect/></g>'
        for css, want in (
                (':root { --c: red } rect { fill: var(--c) }', 'red'),
                ('.a { --c: red } rect { fill: var( --c ) }', 'red'),
                (':root { --c: blue } .a { --c: red } rect { fill: var(--c) }', 'red'),
                (':root { --b: red; --c: var(--b) } rect { fill: var(--c) }', 'red'),
                (':root { --c: 1, 2, 3 } rect { fill: rgb(var(--c)) }', 'rgb(1, 2, 3)'),
                ('rect { fill: var(--c, red) }', 'red'),
                ('rect { fill: var(--c, var(--d, rgb(1, 2, 3))) }', 'rgb(1, 2, 3)'),
                # A variable takes its value where it is declared, not where it is used.
                (':root { --b: red; --c: var(--b) } .a { --b: blue } rect { fill: var(--c) }', 'red'),
                # Names are case-sensitive.
                (':root { --C: red; --c: blue } rect { fill: var(--C) }', 'red'),
                # Unknown and circular variables stay as written, so they are never read as black.
                ('rect { fill: var(--c) }', 'var(--c)'),
                (':root { --b: var(--c); --c: var(--b) } rect { fill: var(--c) }', 'var(--c)'),
                ('rect { fill: var(--c }', 'var(--c')):
            self.assertEqual(self.fills(css, rect), [want], css)
        self.assertEqual(self.fills(':root { --c: red }', '<rect fill="var(--c)"/><rect style="fill: var(--c)"/>'),
                         ['red', 'red'])

    def test_font_units(self):
        f = cc.font_px
        self.assertEqual(f('12', 16), 12)
        self.assertEqual(f('9pt', 16), 12)
        self.assertEqual(f('0.5em', 20), 10)
        self.assertEqual(f('1rem', 99), 16)
        self.assertEqual(f('50%', 20), 10)
        self.assertEqual(f('small', 99), 13)
        self.assertAlmostEqual(f('smaller', 12), 10)
        self.assertAlmostEqual(f('larger', 10), 12)
        self.assertEqual(f('calc(1px)', 14), 14)

    def test_opacity_value(self):
        self.assertEqual(cc.opacity_value('40%'), 0.4)
        self.assertEqual(cc.opacity_value('2'), 1.0)
        self.assertEqual(cc.opacity_value('half'), 1.0)


class Context(unittest.TestCase):
    def chart(self, text, width=None, bgs=None):
        doc = cc.parse_document(text)
        return cc.Chart(cc.top_svgs(doc)[0], doc, cc.Styles(doc), bgs or [], width, 11)

    def test_scale(self):
        self.assertEqual(self.chart('<svg viewBox="0 0 800 600"></svg>', width=400).scale, 0.5)
        self.assertEqual(self.chart('<svg viewBox="0,0,800,600" width="200px"></svg>').scale, 0.25)
        self.assertEqual(self.chart('<svg viewBox="0 0 800 600" width="50%"></svg>').scale, 1.0)
        self.assertEqual(self.chart('<svg width="300"></svg>').scale, 1.0)
        self.assertEqual(self.chart('<svg viewBox="0 0 a b"></svg>').scale, 1.0)
        self.assertEqual(self.chart('<svg viewBox="0 0 0 10"></svg>').scale, 1.0)

    def test_background(self):
        bg = lambda t: cc.to_hex(self.chart(t).bgs[0])  # noqa: E731
        self.assertEqual(bg('<svg style="background-color: #222"></svg>'), '#222222')
        self.assertEqual(bg('<svg style="background: none"></svg>'), '#FFFFFF')
        self.assertEqual(bg('<svg><defs></defs><rect width="100%" height="100%" fill="#101010"/></svg>'), '#101010')
        self.assertEqual(bg('<svg viewBox="0 0 100 50"><rect width="95" height="50" fill="#202020"/></svg>'), '#202020')
        self.assertEqual(bg('<svg viewBox="0 0 100 50"><rect width="10" height="50" fill="#202020"/></svg>'), '#FFFFFF')
        self.assertEqual(bg('<svg viewBox="0 0 100 50"><rect width="x" height="50" fill="#202020"/></svg>'), '#FFFFFF')
        self.assertEqual(bg('<svg><g></g><rect width="100%" height="100%" fill="#101010"/></svg>'), '#FFFFFF')
        self.assertEqual(cc.to_hex(self.chart('<svg></svg>', bgs=[(0, 0, 0)]).bgs[0]), '#000000')

    def test_paint(self):
        c = self.chart('<svg color="#123456"><rect class="mark" fill="currentColor" fill-opacity="0.5"/>'
                       '<path class="mark" fill="none" stroke="#000"/><rect class="mark" fill="url(#g)"/>'
                       '<linearGradient id="g"/></svg>')
        marks = [n for n in c.nodes if c.is_mark(n)]
        p = c.mark_paint(marks[0])
        self.assertEqual((cc.to_hex(p[0]), p[1]), ('#123456', 0.5))
        self.assertEqual(cc.to_hex(c.mark_paint(marks[1])[0]), '#000000')
        self.assertIsNone(c.mark_paint(marks[2]))
        self.assertEqual(c.fill_ref(marks[2]).tag, 'lineargradient')
        self.assertIsNone(c.fill_ref(marks[0]))
        self.assertIsNone(c.attr_up(marks[0], 'data-nothing'))


class Access(unittest.TestCase):
    def test_good_chart_is_clean(self):
        self.assertEqual(items(svg('<rect class="mark" fill="#0072B2"/>')), [])

    def test_names(self):
        bare = '<svg viewBox="0 0 10 10" role="img"><desc>x</desc><text>Source: s</text>'
        self.assertIn(('FAIL', 'A1'), rules(bare + '</svg>'))
        self.assertIn('generic', messages(bare + '<title>Chart.</title></svg>', 'A1')[0])
        self.assertNotIn(('FAIL', 'A1'), rules(bare.replace('role="img"', 'role="img" aria-label="Costs fell"') + '</svg>'))
        labeled = bare.replace('role="img"', 'role="img" aria-labelledby="h q"') + '</svg>'
        self.assertNotIn(('FAIL', 'A1'), rules('<div><h2 id="h">Costs fell</h2>' + labeled + '</div>'))
        self.assertIn(('WARN', 'A1'), rules(svg('', HEAD.replace(' role="img"', ''))))

    def test_descriptions(self):
        head = HEAD.replace('<desc id="d">Sales rose from 20 to 40.</desc>', '')
        self.assertIn(('WARN', 'A2'), rules(svg('', head.replace(' aria-describedby="d"', ''))))
        self.assertNotIn(('WARN', 'A2'), rules('<p id="d">Sales rose.</p>' + svg('', head)))
        fig = '<figure>' + svg('', head.replace(' aria-describedby="d"', '')) + '<figcaption>Sales rose.</figcaption></figure>'
        self.assertNotIn(('WARN', 'A2'), rules(fig))

    def test_data_table(self):
        page = '<html><body>{}' + svg('') + '</body></html>'
        self.assertIn(('WARN', 'A3'), rules(page.format('')))
        self.assertNotIn(('WARN', 'A3'), rules(page.format('<table><tr><th>Year</th></tr></table>')))
        self.assertNotIn(('WARN', 'A3'), rules(page.format('<a href="data.csv">data</a>')))

    def test_no_text(self):
        self.assertIn(('WARN', 'L3'), rules('<svg role="img" aria-label="Costs fell"><desc>x</desc></svg>'))

    def test_motion(self):
        self.assertIn(('FAIL', 'A5'), rules(svg('<animate attributeName="x"/>')))
        self.assertIn(('FAIL', 'A5'), rules(svg('<style>@keyframes f { from { opacity: 0 } }</style>')))
        self.assertIn(('FAIL', 'A5'), rules(svg('<rect style="transition: x 1s"/>')))
        ok = '<style>@media (prefers-reduced-motion: reduce) { * { animation: none } }</style><animate/>'
        self.assertNotIn(('FAIL', 'A5'), rules(svg(ok)))


class Legibility(unittest.TestCase):
    def test_font_size_and_scale(self):
        self.assertIn(('FAIL', 'L1'), rules(svg('<text font-size="10">x</text>')))
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<text font-size="10">x</text>'), min_font=10))
        self.assertIn(('FAIL', 'L1'), rules(svg('<text font-size="16">x</text>'), width=200))
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<text font-size="2" visibility="hidden">x</text>')))
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<text font-size="2"> </text>')))
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<g style="display: none"><text font-size="2">x</text></g>')))

    def test_text_contrast(self):
        self.assertIn(('FAIL', 'L2'), rules(svg('<text fill="#999999">x</text>')))
        self.assertIn(('FAIL', 'L2'), rules(svg('<text fill="#777777">x</text>')))  # 4.48:1
        self.assertNotIn(('FAIL', 'L2'), rules(svg('<text fill="#767676">x</text>')))  # 4.54:1
        self.assertNotIn(('FAIL', 'L2'), rules(svg('<text fill="#949494" font-size="24">x</text>')))
        self.assertNotIn(('FAIL', 'L2'), rules(svg('<text fill="#949494" font-size="19" font-weight="bold">x</text>')))
        self.assertIn(('FAIL', 'L2'), rules(svg('<text fill="#949494" font-size="19" font-weight="600">x</text>')))
        self.assertNotIn(('FAIL', 'L2'), rules(svg('<text fill="none">x</text>')))
        self.assertIn(('FAIL', 'L2'), rules(svg('<text fill="#333">x</text>'), bgs=[(1, 1, 1), (0, 0, 0)]))

    def test_tick_labels(self):
        ticks = lambda *t, extra='': svg('<g data-axis="y">' + ''.join(  # noqa: E731
            f'<text{extra}>{x}</text>' for x in t) + '</g>')
        self.assertEqual(messages(ticks('0', '25', '50', '75'), 'L4'), [])
        self.assertEqual(messages(ticks('0', '2.5K', '5.0K', '7.5K'), 'L4'), [])
        self.assertIn('mix', messages(ticks('0', '2.5K', '5K', '7.5K'), 'L4')[0])
        self.assertIn('mix', messages(ticks('0', '1K', '2M', '3M'), 'L4')[0])
        self.assertEqual(messages(ticks('−10%', '0%', '10%'), 'L4'), [])
        self.assertIn('mix', messages(ticks('0.5', '1.0', '2'), 'L4')[0])
        self.assertIn('steps', messages(ticks('0', '15', '30'), 'L4')[0])
        self.assertIn('steps', messages(ticks('0', '10', '30'), 'L4')[0])
        self.assertEqual(messages(ticks('Jan', 'Feb', 'Mar', '4'), 'L4'), [])
        self.assertEqual(messages(ticks('5', '5', '10'), 'L4'), [])
        self.assertIn(('WARN', 'L3'), rules(ticks('a', extra=' transform="rotate(-45 0 0)"')))
        self.assertNotIn(('WARN', 'L3'), rules(ticks('a', extra=' transform="rotate(0)"')))

    def test_dual_axes(self):
        self.assertIn(('WARN', 'H8'), rules(svg('<g data-axis="y"></g><g data-axis="y2"></g><g data-axis="x"></g>')))
        self.assertNotIn(('WARN', 'H8'), rules(svg('<g data-axis="y"></g><g data-axis="x"></g>')))


class Color(unittest.TestCase):
    def test_untagged(self):
        self.assertIn(('WARN', 'TAG'), rules(svg('<rect fill="#000"/>')))

    def test_mark_contrast(self):
        self.assertIn(('FAIL', 'K4'), rules(svg('<rect class="mark" fill="#F0E442"/>')))
        shown = HEAD.replace('role="img"', 'role="img" data-values-shown="true"')
        self.assertIn(('WARN', 'K4'), rules(svg('<rect class="mark" fill="#F0E442"/>', shown)))
        self.assertNotIn(('FAIL', 'K4'), rules(svg('<rect class="mark" fill="#F0E442"/>'), bgs=[(0.07, 0.07, 0.07)]))

    def series(self, *colors, label=False, dash=False):
        body = ''
        for i, c in enumerate(colors):
            d = f' stroke-dasharray="{i + 1}"' if dash else ''
            body += f'<path data-series="s{i}" fill="none" stroke="{c}"{d}/>'
            if label:
                body += f'<text data-series="s{i}" fill="#000">s{i}</text>'
        return svg(body)

    def test_series_difference(self):
        self.assertEqual(messages(self.series('#0072B2', '#D55E00'), 'K5'), [])
        self.assertIn(('FAIL', 'K5'), rules(self.series('#0072B2', '#0070B5')))
        self.assertIn('ΔE00 5.8, under 10', messages(self.series('#444444', '#555555'), 'K5')[0])
        self.assertEqual({i['level'] for i in items(self.series('#3a7fc0', '#7aa6ff')) if i['rule'] == 'K5'}, {'WARN'})
        cvd = self.series('#ff7f0e', '#2ca02c')
        self.assertTrue(any('protan' in m and 'add direct labels' in m for m in messages(cvd, 'K5')))
        self.assertIn(('FAIL', 'K5'), rules(cvd))
        self.assertNotIn(('FAIL', 'K5'), rules(self.series('#ff7f0e', '#2ca02c', label=True)))
        self.assertNotIn(('FAIL', 'K5'), rules(self.series('#ff7f0e', '#2ca02c', dash=True)))

    def test_tritan_is_a_warning(self):
        msgs = [i for i in items(self.series('#3a7fc0', '#009E73')) if i['rule'] == 'K5']
        self.assertEqual([(i['level'], 'tritan' in i['message']) for i in msgs], [('WARN', True)])

    def test_color_count(self):
        many = svg(''.join(f'<rect data-series="s{v}" fill="#{v:02X}0000"/>' for v in range(0, 255, 28)))
        self.assertIn(('WARN', 'K6'), rules(many))

    def test_untagged_marks_are_one_series(self):
        heat = svg(''.join(f'<rect class="mark" fill="#{v:02X}{v:02X}FF"/>' for v in range(0, 200, 20)))
        self.assertEqual({i['rule'] for i in items(heat)} & {'K5', 'K6'}, set())
        self.assertIn(('FAIL', 'K4'), rules(heat))
        self.assertNotIn(('FAIL', 'K4'), rules(heat.replace('class="mark"', 'class="mark" data-encodes="scale"')))

    def test_lines_use_their_stroke(self):
        body = ('<g data-series="A"><line stroke="#0072B2"/><circle fill="#0072B2"/></g>'
                '<g data-series="B"><line stroke="#D55E00"/><circle fill="#D55E00"/></g>'
                '<polyline data-series="C" stroke="#dddddd"/>')
        found = rules(svg(body))
        self.assertIn(('FAIL', 'K4'), found)
        self.assertNotIn(('FAIL', 'K5'), found)

    def scale(self, *stops, name='g'):
        s = ''.join(f'<stop offset="{i}" stop-color="{c}"/>' for i, c in enumerate(stops))
        return svg(f'<defs><linearGradient id="{name}">{s}</linearGradient></defs>')

    def test_color_scales(self):
        self.assertIn(('FAIL', 'K2'), rules(self.scale('#00007f', '#00ffff', '#ffff00', '#7f0000')))
        self.assertNotIn(('FAIL', 'K2'), rules(self.scale('#440154', '#21918c', '#fde725')))
        self.assertNotIn(('FAIL', 'K2'), rules(self.scale('#fde725', '#21918c', '#440154')))
        self.assertNotIn(('FAIL', 'K2'), rules(self.scale('#b2182b', '#f7f7f7', '#2166ac')))
        self.assertNotIn(('FAIL', 'K2'), rules(self.scale('#67001f', '#f4a582', '#f7f7f7', '#92c5de', '#053061')))
        self.assertIn(('FAIL', 'K2'), rules(self.scale('#000000', '#ffffff', '#000000', '#ffffff', '#000000')))
        self.assertIn(('WARN', 'K2'), rules(self.scale('#000', '#fff', name='jet-map')))
        self.assertEqual(rules(self.scale('#000', '#fff')) & {('FAIL', 'K2')}, set())
        styled = svg('<linearGradient id="h"><stop style="stop-color: #000"/><stop stop-color="none"/>'
                     '<stop stop-color="#888"/><stop stop-color="#fff"/></linearGradient>')
        self.assertNotIn(('FAIL', 'K2'), rules(styled))


class Themes(unittest.TestCase):
    """Charts whose colors come from CSS variables set on a wrapper, as theme-aware pages do."""
    PAGE = ('<html><head><style>.w {{ --a: {a}; --b: {b}; --ink: {ink} }} .w .t {{ fill: var(--ink) }}'
            '.w .pa {{ fill: var(--a) }} .w .pb {{ fill: var(--b) }}</style></head><body><figure class="w">'
            + svg('<g data-series="A"><rect class="pa"/></g><g data-series="B"><circle class="pb" r="4"/></g>'
                  '<text class="t" data-series="A">A</text><text class="t" data-series="B">B</text>')
            + '<table><tr><th>x</th></tr></table></figure></body></html>')

    def page(self, a='#6b5b4b', b='#0b5cad', ink='#1b1f24'):
        return self.PAGE.format(a=a, b=b, ink=ink)

    def test_clear_colors_pass(self):
        self.assertEqual(items(self.page()), [])

    def test_real_problems_are_still_found(self):
        self.assertIn(('FAIL', 'K5'), rules(self.page(b='#6b5b4c')))
        self.assertIn(('FAIL', 'K4'), rules(self.page(b='#dddddd')))
        self.assertIn(('FAIL', 'L2'), rules(self.page(ink='#bbbbbb')))

    def test_background_variable(self):
        doc = cc.parse_document('<svg style="--bg: #222; background: var(--bg)"></svg>')
        chart = cc.Chart(cc.top_svgs(doc)[0], doc, cc.Styles(doc), [], None, 11)
        self.assertEqual(cc.to_hex(chart.bgs[0]), '#222222')

    def test_unreadable_colors_warn_once(self):
        found = items(self.page(a='color-mix(in srgb, red, blue)', b='var(--missing)'))
        self.assertEqual([(i['level'], i['rule']) for i in found], [('WARN', 'CSS')])
        self.assertIn('color-mix(in srgb, red, blue)', found[0]['message'])
        self.assertIn('var(--b)', found[0]['message'])
        fine = '<rect class="mark" fill="url(#p)" stroke="currentColor"/><rect fill="context-fill"/>'
        self.assertNotIn(('WARN', 'CSS'), rules(svg('<pattern id="p"/>' + fine)))


class Honesty(unittest.TestCase):
    def test_three_d(self):
        self.assertIn(('FAIL', 'H4'), rules(svg('<g style="transform: perspective(200px) rotateX(20deg)"></g>')))
        self.assertIn(('FAIL', 'H4'), rules(svg('<g style="transform-style: preserve-3d"></g>')))
        self.assertIn(('FAIL', 'H4'), rules(svg('<rect class="mark" fill="#000" transform="skewX(20)"/>')))
        self.assertNotIn(('FAIL', 'H4'), rules(svg('<g transform="skewX(20)"></g>')))

    def test_effects(self):
        self.assertIn(('FAIL', 'H4'), rules(svg('<g filter="url(#f)"><rect class="mark" fill="#000"/></g>')))
        self.assertNotIn(('FAIL', 'H4'), rules(svg('<rect class="mark" fill="#000" filter="none"/>')))
        grad = '<linearGradient id="g"/><rect class="mark" fill="url(\'#g\')"{}/>'
        self.assertIn(('FAIL', 'H4'), rules(svg(grad.format(''))))
        self.assertNotIn(('FAIL', 'H4'), rules(svg(grad.format(' data-encodes="uncertainty"'))))
        self.assertNotIn(('FAIL', 'H4'), rules(svg('<rect class="mark" fill="url(#missing)"/>')))

    def test_ellipse(self):
        self.assertIn(('FAIL', 'H4'), rules(svg('<ellipse class="mark" rx="10" ry="5" fill="#000"/>')))
        self.assertNotIn(('FAIL', 'H4'), rules(svg('<ellipse class="mark" rx="10" ry="10.0" fill="#000"/>')))

    def bars(self, *bars, extra=''):
        return svg(f'<g data-series="a" fill="#0072B2"{extra}>' + ''.join(
            f'<rect width="{w}" height="{h}" data-value="{v}"/>' for w, h, v in bars) + '</g>')

    def test_bar_lengths(self):
        self.assertNotIn(('FAIL', 'H1'), rules(self.bars((10, 50, 5), (10, 100, 10), (10, 0, 0))))
        self.assertNotIn(('FAIL', 'H1'), rules(self.bars((50, 10, -5), (100, 10, 10))))
        self.assertIn(('FAIL', 'H1'), rules(self.bars((10, 10, 90), (10, 100, 100))))
        self.assertNotIn(('FAIL', 'H1'), rules(self.bars((10, 10, 90), (10, 100, 100), extra=' data-scale="log"')))
        self.assertNotIn(('FAIL', 'H1'), rules(self.bars((10, 10, 9), (10, 10, 9))))
        self.assertIn(('WARN', 'H1'), rules(self.bars((10, 10, 'n/a'))))

    def circles(self, *pairs):
        return svg(''.join(f'<circle class="mark" fill="#000" r="{r}" data-value="{v}"/>' for r, v in pairs))

    def test_symbol_area(self):
        self.assertEqual(messages(self.circles((10, 100), (20, 400)), 'H3'), [])
        self.assertIn(('FAIL', 'H3'), rules(self.circles((10, 10), (20, 20))))
        self.assertIn(('WARN', 'H3'), rules(self.circles((10, 10), (11, 40))))
        self.assertEqual(messages(self.circles((10, 10), (10, 0)), 'H3'), [])

    def test_intervals(self):
        line = '<line data-role="interval" data-series="a" stroke="#000"/>'
        self.assertIn(('FAIL', 'H9'), rules(svg(line)))
        self.assertNotIn(('FAIL', 'H9'), rules(svg(line + '<text>Lines show 95% intervals</text>')))
        self.assertNotIn(('FAIL', 'H9'), rules(svg(line + '<text>Whiskers: ±1 SE</text>')))
        fig = '<figure>' + svg(line) + '<figcaption>Bands are 80% credible intervals.</figcaption></figure>'
        self.assertNotIn(('FAIL', 'H9'), rules(fig))
        bar = '<rect data-series="a" fill="#000"/>' + line + '<text>CI</text>'
        self.assertIn(('WARN', 'H9'), rules(svg(bar)))
        self.assertNotIn(('WARN', 'H9'), rules(svg('<circle data-series="a" fill="#000"/>' + line + '<text>CI</text>')))

    def test_images(self):
        self.assertIn(('WARN', 'H5'), rules(svg('<image href="logo.png"/>')))
        self.assertNotIn(('WARN', 'H5'), rules(svg('<image class="mark" href="icon.png"/>')))


class Exports(unittest.TestCase):
    """Shapes that real chart libraries write."""

    def test_html_tables_without_end_tags(self):
        rows = ''.join(f'<tr><td>{i}<td>{i * 2}' for i in range(2000))
        page = '<html><body><table><tr><th>a<th>b' + rows + '</table>' + svg('') + '<ul><li>a<li>b</ul><p>x<p>y</body></html>'
        doc = cc.parse_document(page)
        table = next(n for n in doc.walk() if n.tag == 'table')
        self.assertEqual(sum(1 for c in table.children if c.tag == 'tr'), 2001)
        self.assertNotIn(('WARN', 'A3'), rules(page))

    def test_point_units_and_font_shorthand(self):
        head = HEAD.replace('viewBox="0 0 400 300"', 'width="300pt" viewBox="0 0 300 225"')
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<text style="font: 10px sans-serif">x</text>', head)))
        self.assertIn(('FAIL', 'L1'), rules(svg('<text style="font: italic 6px/1.2 sans-serif">x</text>')))
        self.assertIn(('FAIL', 'L1'), rules(svg('<text style="font: small-caps x-small serif">x</text>')))
        self.assertNotIn(('FAIL', 'L1'), rules(svg('<text style="font: bold serif">x</text>')))
        bold = '<text fill="#949494" style="font: {} 19px sans-serif">x</text>'
        self.assertNotIn(('FAIL', 'L2'), rules(svg(bold.format('bold'))))
        self.assertNotIn(('FAIL', 'L2'), rules(svg(bold.format('italic 700'))))
        self.assertIn(('FAIL', 'L2'), rules(svg(bold.format('italic'))))
        self.assertIn(('FAIL', 'L1'), rules(svg('<text font-size="16">x</text>', HEAD.replace(
            'viewBox="0 0 400 300"', 'width="2in" viewBox="0 0 400 300"'))))

    def test_hidden_and_transparent_text(self):
        for attr in ('opacity="0"', 'fill-opacity="0"'):
            self.assertNotIn(('FAIL', 'L2'), rules(svg(f'<text {attr} fill="#eee">tip</text>')))

    def test_patterns_are_a_valid_cue(self):
        body = '<pattern id="hatch"/><rect class="mark" fill="url(#hatch)" stroke="#000"/>'
        self.assertNotIn(('FAIL', 'H4'), rules(svg(body)))

    def test_motion_detection(self):
        self.assertNotIn(('FAIL', 'A5'), rules(svg('<style>.mark { transition: none }</style><rect style="animation: none"/>')))
        page = '<html><head><style>@keyframes spin {}</style></head><body>' + svg('') + '</body></html>'
        self.assertNotIn(('FAIL', 'A5'), rules(page))
        for css in ('transition: 0s', 'transition: all 0s', 'transition: opacity 0ms ease', 'transition: opacity',
                    'animation: none'):
            self.assertNotIn(('FAIL', 'A5'), rules(svg(f'<style>.mark {{ {css} }}</style><rect style="{css}"/>')), css)
        for css in ('transition: opacity 0.3s', 'animation: spin 1s infinite', 'animation-name: spin',
                    'animation: spin'):
            self.assertIn(('FAIL', 'A5'), rules(svg(f'<style>.mark {{ {css} }}</style>')), css)
            self.assertIn(('FAIL', 'A5'), rules(svg(f'<rect style="{css}"/>')), css)
        moving_chart = svg('<animate attributeName="x"/>')
        calm_chart = svg('<style>@media (prefers-reduced-motion: reduce) { * { animation: none } }</style>')
        both = items('<html><body>' + calm_chart + moving_chart + '</body></html>')
        self.assertEqual([i['rule'] for i in both if i['rule'] == 'A5'], ['A5'])
        shared = '<html><head><style>@media (prefers-reduced-motion: reduce) {}</style></head><body>' + moving_chart
        self.assertNotIn(('FAIL', 'A5'), rules(shared + '</body></html>'))
        d3 = '<html><body>' + svg('') + '<script>bars.transition().duration(500)</script></body></html>'
        self.assertIn(('FAIL', 'A5'), rules(d3))

    def test_axis_titles_and_log_axes(self):
        axis = lambda inner, extra='': svg(f'<g data-axis="y"{extra}>' + inner + '</g>')  # noqa: E731
        self.assertNotIn(('WARN', 'L3'), rules(axis('<text transform="rotate(-90)">Revenue</text>')))
        self.assertNotIn(('WARN', 'L3'), rules(axis('<text transform="rotate(0 10 90)">Revenue</text>')))
        self.assertIn(('WARN', 'L3'), rules(axis('<text transform="rotate(-90)">2020</text>')))
        log = ''.join(f'<text>{v}</text>' for v in ('1', '10', '100', '1000'))
        self.assertIn(('WARN', 'L4'), rules(axis(log)))
        self.assertNotIn(('WARN', 'L4'), rules(axis(log, ' data-scale="log"')))
        titled = ''.join(f'<text>{v}</text>' for v in ('0', '10', '20')) + '<text>Year (2024 dollars)</text>'
        self.assertNotIn(('WARN', 'L4'), rules(axis(titled)))

    def test_scale_names(self):
        spectral = svg('<linearGradient id="Spectral"><stop stop-color="#000"/><stop stop-color="#fff"/></linearGradient>')
        self.assertNotIn(('WARN', 'K2'), rules(spectral))


class Guidance(unittest.TestCase):
    def test_source_line(self):
        head = HEAD.replace('<text x="0" y="290" font-size="12">Source: test data</text>', '')
        self.assertIn(('WARN', 'G3'), rules(svg('', head)))
        self.assertNotIn(('WARN', 'G3'), rules('<figure>' + svg('', head) + '<p>Data: survey, 2024</p></figure>'))
        self.assertNotIn(('WARN', 'G3'), rules(svg('<text>Data source: World Bank</text>', head)))


class Palette(TempDir):
    def palette(self, value, *args):
        rep = cc.Report()
        extra = cc.check_palette(cc.colors_from(value, 'p'), [(1.0, 1.0, 1.0)], rep)
        return rep, extra

    def test_okabe_ito(self):
        rep, extra = self.palette(OKABE_ITO)
        self.assertEqual({i['rule'] for i in rep.items}, {'K4'})
        worst = {k: min(p[k] for p in extra['pairs']) for k in ('normal', 'protan', 'deutan', 'tritan')}
        self.assertGreater(worst['normal'], 20)
        self.assertGreater(min(worst['protan'], worst['deutan'], worst['tritan']), 10)
        self.assertEqual(extra['lightness'][0], {'color': '#0072B2', 'L': 46.0})

    def test_default_cycle_fails_cvd(self):
        rep, _ = self.palette(TAB10)
        found = {(i['level'], i['rule']) for i in rep.items}
        self.assertTrue({('WARN', 'K6'), ('FAIL', 'K5')} <= found)

    def test_near_duplicates(self):
        rep, extra = self.palette('#0072B2,#0070B5')
        self.assertIn(('FAIL', 'K5'), {(i['level'], i['rule']) for i in rep.items})
        rep, _ = self.palette('#3a7fc0,#7aa6ff')
        self.assertIn(('WARN', 'K5'), {(i['level'], i['rule']) for i in rep.items})
        rep, extra = self.palette('#000000')
        self.assertIsNone(extra['min_lightness_gap'])

    def test_tritan_only_warns(self):
        rep, _ = self.palette('#3a7fc0,#009E73')
        self.assertEqual({i['level'] for i in rep.items if 'tritan' in i['message']}, {'WARN'})

    def test_colors_from(self):
        self.assertEqual(len(cc.colors_from('rgb(1, 2, 3), #fff', 'x')), 2)
        with self.assertRaises(ValueError):
            cc.colors_from('#fff,nope', 'x')


class CommandLine(TempDir):
    def test_ok_and_json(self):
        path = self.write('ok.svg', svg('<rect class="mark" fill="#0072B2"/>'))
        out = os.path.join(self.root, 'r.json')
        code, stdout, _ = run('check_chart', path, '--json', out)
        self.assertEqual(code, 0, stdout)
        self.assertIn('OK: 0 fail, 0 warn', stdout)
        with open(out, encoding='utf-8') as fh:
            self.assertEqual(json.load(fh)['fail'], 0)

    def test_fail_and_strict(self):
        bad = self.write('bad.svg', svg('<text font-size="6">x</text>'))
        code, stdout, _ = run('check_chart', bad)
        self.assertEqual(code, 1)
        self.assertIn('FAIL [L1] line 1', stdout)
        warn = self.write('warn.svg', svg('<rect/>'))
        self.assertEqual(run('check_chart', warn)[0], 0)
        self.assertEqual(run('check_chart', warn, '--strict')[0], 1)

    def test_html_with_two_charts(self):
        page = self.write('p.html', '<html><body><table><th>x</th></table>' + svg('') + svg('') + '</body></html>')
        code, stdout, _ = run('check_chart', page, '--bg', '#ffffff', '--bg', 'rgba(255,255,255,0.5)')
        self.assertEqual(code, 0, stdout)
        self.assertEqual(stdout.count('== chart'), 2)

    def test_palette(self):
        code, stdout, _ = run('check_chart', '--palette', OKABE_ITO, '--bg', '#121212', '--json',
                              os.path.join(self.root, 'p.json'))
        self.assertEqual(code, 0, stdout)
        self.assertIn('lightness L*:', stdout)
        self.assertIn('ΔE00 #E69F00 #56B4E9', stdout)

    def test_parser_crash_is_bad_input(self):
        path = self.write('x.svg', svg(''))
        real = cc.parse_document
        cc.parse_document = lambda text: (_ for _ in ()).throw(RuntimeError('boom'))
        try:
            import contextlib
            import io
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cc.main([path]), 2)
            self.assertIn('RuntimeError: boom', err.getvalue())
        finally:
            cc.parse_document = real

    def test_unwritable_json_is_bad_input(self):
        path = self.write('ok.svg', svg('<rect class="mark" fill="#0072B2"/>'))
        code, _, err = run('check_chart', path, '--json', os.path.join(self.root, 'no-such-dir', 'r.json'))
        self.assertEqual(code, 2)
        self.assertIn('cannot write --json file', err)

    def test_bad_input(self):
        self.assertEqual(run('check_chart')[0], 2)
        self.assertEqual(run('check_chart', os.path.join(self.root, 'missing.svg'))[0], 2)
        self.assertEqual(run('check_chart', self.write('none.html', '<p>no chart</p>'))[0], 2)
        code, _, err = run('check_chart', '--palette', '#fff', '--bg', 'nope')
        self.assertEqual(code, 2)
        self.assertIn('not a color', err)


if __name__ == '__main__':
    unittest.main()
