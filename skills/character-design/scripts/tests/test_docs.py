"""The skill's docs agree with each other and with design_passes.py (R1, R3, R4, R6)."""
import os
import re
import unittest

from test_design_passes import D, SCRIPTS

SKILL_DIR = os.path.dirname(SCRIPTS)
REFS = os.path.join(SKILL_DIR, 'references')
STYLES = ('american-cartoon', 'classic', 'storyboard', 'anime')


def read(*parts):
    with open(os.path.join(SKILL_DIR, *parts), encoding='utf-8') as fh:
        return fh.read()


def docs():
    """(relative path, text) of every markdown file in the skill."""
    for base, _, names in os.walk(SKILL_DIR):
        for n in sorted(names):
            if n.endswith('.md'):
                path = os.path.join(base, n)
                yield os.path.relpath(path, SKILL_DIR), read(os.path.relpath(path, SKILL_DIR))


class Docs(unittest.TestCase):
    def test_frontmatter_has_the_required_fields(self):
        text = read('SKILL.md')
        m = re.match(r'---\n(.*?)\n---\n', text, re.S)
        self.assertIsNotNone(m)
        fields = dict(line.split(':', 1) for line in m.group(1).splitlines())
        self.assertEqual(set(fields), {'name', 'description', 'version', 'tags'})
        self.assertEqual(fields['name'].strip(), 'character-design')
        self.assertRegex(fields['version'].strip(), r'^\d+\.\d+\.\d+$')
        self.assertRegex(fields['tags'].strip(), r'^\[.+\]$')

    def test_every_style_file_exists_and_is_linked(self):
        skill = read('SKILL.md')
        for s in STYLES:
            with self.subTest(style=s):
                text = read('references', 'styles', s + '.md')
                self.assertIn('## Authoritative references', text)
                self.assertIn(f'(references/styles/{s}.md)', skill)

    def test_relative_links_resolve(self):
        for rel, text in docs():
            for target in re.findall(r'\]\((?!https?://)([^)#]+)', text):
                with self.subTest(doc=rel, link=target):
                    self.assertTrue(os.path.exists(os.path.join(SKILL_DIR, os.path.dirname(rel), target)))

    def test_section_references_exist_in_principles(self):
        sections = set(re.findall(r'^## §(\d+)', read('references', 'principles.md'), re.M))
        for rel, text in docs():
            if rel.endswith('principles.md'):
                continue
            for n in re.findall(r'§(\d+)', text):  # bare §N (checklist Basis column) and "principles §N"
                with self.subTest(doc=rel, section=n):
                    self.assertIn(n, sections)

    def test_pass_file_names_and_exit_codes_match_the_script(self):
        skill = read('SKILL.md')
        for name in ('silhouette.png', 'values.png', 'thumb.png', 'ruler.png'):
            with self.subTest(name=name):
                self.assertIn(name, skill)
                self.assertIn(name, D.__doc__)
        self.assertIn('Exit 2 means bad input or a bad option; exit 3 means', skill)
        self.assertIn('2 bad input', D.__doc__)
        self.assertIn('3 no character found', D.__doc__)

    def test_checklist_thresholds_match_the_script_flags(self):
        checklist = read('references', 'checklist.md')
        src = read('scripts', 'design_passes.py')
        self.assertIn('Over about 35%', checklist)
        self.assertIn('PATCH_FLAG = 0.35', src)
        self.assertIn('about 0.45 or more', checklist)
        self.assertIn('SPREAD_FLAG = 0.45', src)

    def test_no_internal_or_personal_markers(self):
        banned = re.compile(r'\b(amazon|aws|amzn|brazil|midway|code\.amazon|corp\.)\b|@[a-z0-9-]+\.(com|dev)',
                            re.I)
        for rel, text in docs():
            with self.subTest(doc=rel):
                self.assertIsNone(banned.search(text))
        self.assertIsNone(banned.search(read('scripts', 'design_passes.py')))
