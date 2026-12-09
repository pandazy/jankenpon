"""The reference files keep the IP and grading rules (R2, R4): no images, every trait graded."""
import os
import re
import unittest

from test_design_passes import SCRIPTS

SKILL_DIR = os.path.dirname(SCRIPTS)
REFS = os.path.join(SKILL_DIR, 'references')
# An embedded image, or a link to an image file. (The pass images, such as values.png, are named in text.)
IMAGE = re.compile(r'!\[|<img\b|\]\([^)]*\.(png|jpe?g|gif|webp|svg)\)|https?://\S+\.(png|jpe?g|gif|webp|svg)\b', re.I)


def read(path):
    with open(path, encoding='utf-8') as fh:
        return fh.read()


class ReferenceRules(unittest.TestCase):
    def test_no_images_in_the_references(self):
        for base, _, names in os.walk(REFS):
            for n in names:
                path = os.path.join(base, n)
                with self.subTest(file=os.path.relpath(path, SKILL_DIR)):
                    self.assertTrue(n.endswith('.md'), 'only markdown files belong in references/')
                    self.assertIsNone(IMAGE.search(read(path)))

    def test_every_anime_reference_trait_is_graded(self):
        text = read(os.path.join(REFS, 'styles', 'anime-references.md'))
        sections = re.split(r'^Traits to apply', text, flags=re.M)[1:]
        self.assertEqual(len(sections), 4)
        for section in sections:
            heading, _, body = section.partition('\n')
            all_u = 'all **U**' in heading
            rows = [ln for ln in body.split('\n## ')[0].splitlines() if re.match(r'\| AR-[A-Z]\d+ \|', ln)]
            self.assertTrue(rows)
            for row in rows:
                with self.subTest(row=row.split('|')[1].strip()):
                    if not all_u:
                        self.assertRegex(row.rstrip(' |').rsplit('|', 1)[1], r'^\s*(U|D|C|E|H)\b')

    def test_originality_item_is_first_and_referenced(self):
        checklist = read(os.path.join(REFS, 'checklist.md'))
        sections = re.findall(r'^## ([A-Z])\. ', checklist, re.M)
        self.assertEqual(sections[0], 'O')
        self.assertRegex(checklist, r'\| O1 \| must \|')
        skill = read(os.path.join(SKILL_DIR, 'SKILL.md'))
        step1 = skill.split('## Step 1', 1)[1].split('## Step 2', 1)[0]
        step6 = skill.split('## Step 6', 1)[1].split('\n## ', 1)[0]
        for text in (step1, step6, read(os.path.join(REFS, 'styles', 'anime-references.md'))):
            self.assertIn('O1', text)
        for text in (step1, read(os.path.join(REFS, 'styles', 'anime-references.md'))):
            self.assertIn('publicly released', text)

    def test_style_files_point_to_the_shared_grade_scale(self):
        for n in sorted(os.listdir(os.path.join(REFS, 'styles'))):
            with self.subTest(file=n):
                self.assertIn('](../principles.md)', read(os.path.join(REFS, 'styles', n)))
