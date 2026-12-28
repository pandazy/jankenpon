"""Tests for asvs.py: loading, checklist, report checks and Markdown output."""
import json
import os
import unittest

from helpers import CSV, TempDir, load, run

asvs = load('asvs')


class Fixture(TempDir):
    def setUp(self):
        super().setUp()
        self.std = self.write('ASVS_9.8.7_en.csv', CSV)

    def skeleton(self, *extra):
        self.n = getattr(self, 'n', 0) + 1
        name = f'skeleton{self.n}.json'
        code, out, err = run('asvs', 'checklist', self.std, '--level', '2', '--out', self.path(name), *extra)
        self.assertEqual(code, 0, err)
        return self.read_json(name)

    def filled(self, **override):
        r = self.skeleton()
        r['scope'] = 'the order service, its API layer and its config'
        verdicts = {
            'V1.1.1': {'verdict': 'pass', 'evidence': 'read', 'locations': ['src/out.py:12'],
                       'note': 'the shared encoder escapes all output'},
            'V1.1.2': {'verdict': 'fail', 'evidence': 'observed', 'locations': ['src/a.py:3', 'src/b.py:9-14'],
                       'note': 'the export path skips the encoder', 'fix': 'route exports through the encoder'},
            'V2.1.1': {'verdict': 'not-applicable', 'note': 'no feature of this kind; searched manifests'},
            'V10.1.1': {'verdict': 'not-verified', 'note': 'set by the proxy, not in this repo',
                        'to_verify': 'read the proxy config'},
        }
        for it in r['items']:
            it.update(verdicts[it['id']])
        r.update(override)
        return r

    def check(self, report, *extra):
        self.write('r.json', report)
        return run('asvs', 'check', self.path('r.json'), '--standard', self.std, *extra)


class TestLoad(Fixture):
    def test_csv_and_flat_json_agree(self):
        rows = asvs.load_standard(self.std)
        flat = [{'chapter_id': r['chapter_id'], 'chapter_name': r['chapter_name'],
                 'section_name': r['section'], 'req_id': r['req_id'],
                 'L': str(r['level']), 'req_description': r['description']} for r in rows]
        j = self.write('x.flat.json', {'requirements': flat})
        self.assertEqual(asvs.load_standard(j), rows)
        self.assertEqual(rows[0]['description'], 'Verify that alpha one, with a comma.')
        bare = self.write('bare.json', flat)
        self.assertEqual(asvs.load_standard(bare), rows)

    def test_bad_files(self):
        cases = {
            'missing.csv': None,
            'empty.json': {'requirements': []},
            'nested.json': {'Requirements': [{'Ordinal': 1}]},
            'shape.json': {'requirements': [{'req_id': 'V1.1.1'}]},
            'level.csv': 'chapter_id,req_id,L\nV1,V1.1.1,high\n',
            'broken.json': '{not json',
            'pre-release.csv': 'chapter_id,req_id,req_description,L\nV1,V1.1.1,[P:GRAMMAR] Verify that alpha one.,1\n',
            'pre-release-inside.csv': 'chapter_id,req_id,req_description,L\nV1,V1.1.1,Verify that the [P:WORDING] alpha one.,1\n',
        }
        for name, body in cases.items():
            p = self.path(name) if body is None else self.write(name, body)
            with self.subTest(name), self.assertRaises(asvs.Error):
                asvs.load_standard(p)

    def test_cite(self):
        self.assertEqual(asvs.cite('5.0.0', 'V1.2.5'), 'v5.0.0-1.2.5')
        self.assertEqual(asvs.cite('5.0.0', '1.2.5'), 'v5.0.0-1.2.5')


class TestChecklist(Fixture):
    def test_level_is_cumulative_and_skeleton_written(self):
        r = self.skeleton()
        self.assertEqual([i['id'] for i in r['items']], ['V1.1.1', 'V1.1.2', 'V2.1.1', 'V10.1.1'])
        self.assertEqual(r['asvs_version'], '9.8.7')
        self.assertEqual(r['source_sha256'], asvs.sha256(self.std))
        self.assertEqual({i['verdict'] for i in r['items']}, {'todo'})

    def test_prints_grouped_list(self):
        code, out, _ = run('asvs', 'checklist', self.std, '--level', '1')
        self.assertEqual(code, 0)
        self.assertIn('## V1 Alpha', out)
        self.assertIn('- [ ] v9.8.7-1.1.1 (L1)', out)
        self.assertNotIn('1.1.2', out)
        self.assertIn('2 requirements in scope (ASVS 9.8.7, level 1, all chapters)', out)

    def test_chapter_filter_and_version_flag(self):
        std = self.write('standard.csv', CSV)
        code, out, _ = run('asvs', 'checklist', std, '--level', '3', '--chapter', 'V1', '--version', '1.0.0')
        self.assertEqual(code, 0)
        self.assertIn('3 requirements in scope (ASVS 1.0.0, level 3, chapters V1)', out)
        self.assertNotIn('V2', out.replace('V1', ''))

    def test_quiet_prints_count_only(self):
        code, out, _ = run('asvs', 'checklist', self.std, '--level', '2', '--quiet')
        self.assertEqual(code, 0)
        self.assertNotIn('- [ ]', out)
        self.assertIn('4 requirements in scope', out)

    def test_errors(self):
        nameless = self.write('standard.csv', CSV)
        self.skeleton()
        cases = [
            (['checklist', self.std, '--level', '4'], 'must be 1, 2 or 3'),
            (['checklist', nameless, '--level', '1'], 'pass --version'),
            (['checklist', self.std, '--level', '1', '--chapter', 'V99'], 'unknown chapter'),
            (['checklist', self.std, '--level', '1', '--out', self.path('skeleton1.json')], 'not overwriting'),
            (['checklist', self.std, '--level', '1', '--out', self.path('no/such/dir/r.json')], 'cannot write'),
        ]
        for args, msg in cases:
            with self.subTest(msg):
                code, _, err = run('asvs', *args)
                self.assertEqual(code, 2)
                self.assertIn(msg, err)


class TestCheck(Fixture):
    def fails(self, report):
        code, out, _ = self.check(report)
        self.assertEqual(code, 1, out)
        return out

    def tables(self, report, name='tables.md'):
        """Check a good report with --tables; return what was printed and what was written."""
        code, printed, err = self.check(report, '--tables', self.path(name))
        self.assertEqual(code, 0, printed + err)
        with open(self.path(name), encoding='utf-8') as fh:
            return printed, fh.read()

    def test_good_report_writes_tables(self):
        printed, out = self.tables(self.filled())
        self.assertEqual(printed.splitlines()[0], 'OK')
        self.assertIn('Result: does not meet level 2 (1 failed)', printed)
        self.assertNotIn('src/', printed)
        self.assertTrue(out.startswith('**Confidential.**'))
        self.assertIn('**Result:** does not meet level 2 (1 failed)', out)
        self.assertIn('| v9.8.7-1.1.2 A one | L2 | src/a.py:3, src/b.py:9-14 | the export path skips the encoder |', out)
        self.assertIn('| V10 Kappa | 0 | 0 | 0 | 1 |', out)
        self.assertIn('### Passed (1)', out)
        self.assertIn('CC BY-SA 4.0', out)

    def test_result_lines(self):
        r = self.filled()
        for it in r['items']:
            if it['verdict'] == 'fail':
                it.update(verdict='pass')
        _, out = self.tables(r, 't1.md')
        self.assertIn('level 2 not shown (1 not verified)', out)
        self.assertIn('### Failed (0)\n\nNone.', out)
        for it in r['items']:
            if it['verdict'] == 'not-verified':
                it.update(verdict='pass', evidence='read', locations=['cfg/proxy.conf:4'])
        printed, _ = self.tables(r, 't2.md')
        self.assertIn('Result: meets level 2 for the scope', printed)

    def test_tables_need_a_good_report_and_a_new_file(self):
        bad = self.filled()
        bad['scope'] = ''
        code, _, _ = self.check(bad, '--tables', self.path('t.md'))
        self.assertEqual(code, 1)
        self.assertFalse(os.path.exists(self.path('t.md')))
        self.write('t.md', 'mine')
        code, out, err = self.check(self.filled(), '--tables', self.path('t.md'))
        self.assertEqual(code, 2)
        self.assertNotIn('OK', out)
        self.assertIn('cannot write', err)
        with open(self.path('t.md'), encoding='utf-8') as fh:
            self.assertEqual(fh.read(), 'mine')

    def test_lowest_failed_level_is_named(self):
        r = self.filled()
        r['items'][0].update(verdict='fail', evidence='read', locations=['a.py:1'], note='gap', fix='close it')
        _, out, _ = self.check(r)
        self.assertIn('does not meet level 2 (2 failed); it does not meet level 1 either', out)

    def test_partial_review(self):
        code, _, err = run('asvs', 'checklist', self.std, '--level', '1', '--chapter', 'V1',
                           '--out', self.path('p.json'))
        self.assertEqual(code, 0, err)
        r = self.read_json('p.json')
        r['scope'] = 'output layer'
        r['items'][0].update(verdict='pass', evidence='read', locations=['a.py:1'], note='ok')
        _, out, _ = self.check(r)
        self.assertIn('nothing failed in these chapters, which does not show that the level is met', out)
        r['items'][0].update(verdict='fail', fix='close it')
        _, out, _ = self.check(r)
        self.assertIn('Result: does not meet level 1 (1 failed); partial review', out)

    def test_coverage_and_scope(self):
        r = self.filled()
        r['items'] = [i for i in r['items'] if i['id'] != 'V2.1.1']
        r['items'].append(dict(r['items'][0]))
        r['items'].append({'id': 'V1.2.1', 'level': 3, 'verdict': 'not-applicable', 'note': 'x'})
        r['items'].append({'id': 'V7.7.7', 'verdict': 'pass'})
        r['items'].append('junk')
        out = self.fails(r)
        self.assertIn('item V2.1.1: in scope but missing', out)
        self.assertIn('item V1.1.1: duplicate id', out)
        self.assertIn('item V1.2.1: outside the scope (level 2)', out)
        self.assertIn('item V7.7.7: not a requirement', out)
        self.assertIn('item 7: must be an object', out)

    def test_item_rules(self):
        r = self.filled()
        a, b, c, d = r['items']
        a.update(evidence='inferred')
        b.update(fix='', locations=['no line number'], level=1)
        c.update(verdict='todo')
        d.update(verdict='maybe')
        out = self.fails(r)
        self.assertIn('item V1.1.1: a pass needs evidence "observed" or "read"', out)
        self.assertIn('item V1.1.2: missing or empty "fix"', out)
        self.assertIn("location must look like path:line, got 'no line number'", out)
        self.assertIn('"level" is 1, the standard says 2', out)
        self.assertIn('item V2.1.1: verdict not decided yet', out)
        self.assertIn('item V10.1.1: verdict must be one of', out)

    def test_evidence_and_location_shapes(self):
        r = self.filled()
        r['items'][0].update(evidence='hunch', locations='src/out.py:12')
        r['items'][1].update(locations=[])
        out = self.fails(r)
        self.assertIn('evidence must be one of observed, read, inferred', out)
        self.assertIn('"locations" must be a list', out)
        self.assertIn('item V1.1.2: a fail needs at least one location', out)

    def test_header_rules(self):
        r = self.filled(scope='', level=7, chapters='V1', source_sha256='0' * 64)
        out = self.fails(r)
        self.assertIn('missing or empty "scope"', out)
        self.assertIn('"level" must be 1, 2 or 3', out)
        self.assertIn('"chapters" must be a list', out)
        self.assertIn('does not match the standard file', out)
        self.assertIn('outside the scope', self.fails(self.filled(level=1)))
        self.assertIn('"items" must be a list', self.fails(self.filled(items={})))
        self.assertIn('report must be a JSON object', self.fails([]))

    def test_sensitive_values_flagged(self):
        samples = {
            'private key': '-----BEGIN RSA PRIVATE KEY-----',
            'signed token': 'eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.SflKxwRJSMeKKF2Q',
            'long random-looking key': 'k9Xq2LmP4vR8sT1wY6zA3bC5dE7fG0hJ2kL',
            'credential value': 'password = hunter2hunter2',
            'email address': 'contact someone@example.org',
            'URL': 'see https://internal.example/page',
            'IP address': 'host 10.1.2.3 answers',
        }
        for name, value in samples.items():
            with self.subTest(name):
                r = self.filled()
                r['items'][0]['note'] = value
                self.assertIn(f'looks like it holds a {name}', self.fails(r))

    def test_redaction_and_plain_text_allowed(self):
        r = self.filled()
        r['items'][0]['note'] = 'token: [REDACTED]; uses library 4.2.1; see src/x.py:3'
        code, out, _ = self.check(r)
        self.assertEqual(code, 0, out)

    def test_long_paths_are_not_keys(self):
        r = self.filled()
        long_path = 'src/main/java/com/example/v2service/OrderServiceImpl'
        r['items'][0]['locations'] = [f'{long_path}:142', f'{long_path}.java:7-9']
        r['items'][0]['note'] = f'see {long_path}.java and {long_path}:142'
        code, out, _ = self.check(r)
        self.assertEqual(code, 0, out)

    def test_key_next_to_a_path_still_flagged(self):
        r = self.filled()
        r['items'][0]['note'] = 'in src/a.py:3 the value k9Xq2LmP4vR8sT1wY6zA3bC5dE7fG0hJ2kL is set'
        self.assertIn('long random-looking key', self.fails(r))

    def test_markdown_escapes_cells(self):
        r = self.filled()
        r['items'][1]['note'] = 'a | b\nc'
        _, out = self.tables(r)
        self.assertIn('a \\| b c', out)

    def test_missing_standard_is_a_clean_error(self):
        self.write('r.json', self.filled())
        code, _, err = run('asvs', 'check', self.path('r.json'), '--standard', self.path('gone.csv'))
        self.assertEqual(code, 2)
        self.assertIn('cannot read standard', err)

    def test_unreadable_report(self):
        self.write('bad.json', '{')
        code, _, err = run('asvs', 'check', self.path('bad.json'), '--standard', self.std)
        self.assertEqual(code, 2)
        self.assertIn('cannot read report', err)


if __name__ == '__main__':
    unittest.main()
