"""Tests for start_check.py and side_by_side.py, with a stand-in for the claude command.
Run: python3 -I -m unittest discover -s <scripts>/tests -t <scripts>/tests"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import side_by_side  # noqa: E402
import start_check  # noqa: E402

FAKE = '''#!%s
import json, os, sys, time
q = sys.stdin.read()
def use(tool, **given):
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": tool, "input": given}]}}), flush=True)
assert "--setting-sources" in sys.argv and os.path.exists(".claude/skills/notes/SKILL.md")
if "hang" in q: time.sleep(60)
if "readfirst" in q: use("Read", file_path="call.txt"); use("Skill", skill="notes")
if "openonly" in q: use("Read", file_path="/p/.claude/skills/notes/SKILL.md")
if "other" in q: use("Skill", skill="digest")
if "start" in q: use("Skill", skill="notes")
if "file" in q: assert os.path.exists("call.txt")
bad = "broken" in q
print(json.dumps({"type": "result", "subtype": "error_max_budget_usd" if bad else "success", "is_error": bad}), flush=True)
if "slowend" in q: time.sleep(60)
'''


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, rel, text):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f:
            f.write(text)
        return p

    def call(self, main, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()


class StartCheck(Base):
    def run_check(self, requests, *more):
        self.write('skill/SKILL.md', '---\nname: notes\ndescription: x\n---\n')
        self.write('files/call.txt', 'hello')
        fake = self.write('claude', FAKE % sys.executable)
        os.chmod(fake, 0o755)
        return self.call(start_check.main, '--skill', self.tmp + '/skill', '--requests', self.write('r.txt', requests),
                         '--model', 'm', '--files', self.tmp + '/files', '--claude', fake, *more)

    def test_counts_right_and_wrong(self):
        code, out, _ = self.run_check('yes: start it\nno: nothing here\n\nYES: ignored\nno: other one\n')
        self.assertEqual(code, 1)
        self.assertIn('notes: 3 of 4 as wanted', out)
        self.assertIn('WRONG  wanted start, not started: ignored', out)

    def test_counts_a_start_after_another_tool(self):
        self.assertEqual(self.run_check('yes: readfirst\n')[0], 0)

    def test_names_the_other_skills(self):
        out = self.run_check('no: other\nno: other start\n')[1]
        self.assertIn('ok     wanted no start, not started (but digest): other', out)
        self.assertIn('WRONG  wanted no start, started after digest: other start', out)

    def test_an_opened_skill_file_is_not_a_start(self):
        code, out, _ = self.run_check('no: openonly\nyes: openonly start\n')
        self.assertEqual(code, 0)
        self.assertIn('not started (but file of notes): openonly', out)
        self.assertIn('started after file of notes: openonly start', out)

    def test_files_are_there(self):
        self.assertEqual(self.run_check('no: file\n')[0], 0)

    def test_a_failed_session_is_not_a_miss(self):
        code, out, _ = self.run_check('yes: start\nno: broken\n')
        self.assertEqual(code, 2)
        self.assertIn('1 failed and prove nothing', out)

    def test_stops_when_the_first_session_hangs(self):
        t = time.time()
        code, _, err = self.run_check('yes: hang\nyes: start\n', '--timeout', '1')
        self.assertEqual(code, 2)
        self.assertIn('no answer in 1 s', err)
        self.assertLess(time.time() - t, 20)

    def test_keeps_an_answer_that_came_before_the_time_limit(self):
        code, out, _ = self.run_check('no: slowend\n', '--timeout', '2')
        self.assertEqual(code, 0)
        self.assertIn('not started: slowend', out)

    def test_works_when_an_ended_session_cannot_be_killed(self):
        real = os.killpg

        def mac_killpg(pid, sig):  # macOS says "not permitted" for a session that has already ended
            try:
                real(pid, sig)
            finally:
                raise PermissionError(1, 'Operation not permitted')

        with mock.patch.object(os, 'killpg', mac_killpg):
            code, out, err = self.run_check('no: nothing here\nyes: start\n')
        self.assertEqual((code, err), (0, ''))
        self.assertIn('2 of 2 as wanted', out)

    def test_bad_input(self):
        self.assertIn('line 1', self.run_check('maybe: x\n')[2])
        self.assertEqual(self.run_check('\n')[0], 2)
        self.assertIn('not found', self.run_check('yes: x\n', '--claude', '/no/such/claude')[2])

    def test_leaves_no_project_behind(self):
        old, tempfile.tempdir = tempfile.tempdir, self.tmp
        try:
            self.run_check('yes: start\n')
        finally:
            tempfile.tempdir = old
        self.assertFalse([d for d in os.listdir(self.tmp) if d.startswith('start-check-')])

    def test_takes_only_sign_in_settings(self):
        self.write('.claude/settings.json', '{"awsCredentialExport": "cmd", "env": {"TOKEN": "x"}, "hooks": {}}')
        self.assertEqual(start_check.sign_in_settings(self.tmp), {'awsCredentialExport': 'cmd'})
        self.assertEqual(start_check.sign_in_settings(self.tmp + '/none'), {})


class SideBySide(Base):
    def test_page(self):
        self.write('old/a.md', 'one <script>x</script>')
        self.write('new/a.txt', 'two & three')
        self.write('new/b.md', 'only new')
        self.write('req/a.txt', 'do <it>')
        p = self.tmp + '/p.html'
        code, _, _ = self.call(side_by_side.main, p, 'Old', self.tmp + '/old', 'New', self.tmp + '/new', '--requests', self.tmp + '/req')
        with open(p) as f:
            text = f.read()
        self.assertEqual(code, 0)
        self.assertNotIn('<script>', text)
        for s in ('one &lt;script&gt;', 'two &amp; three', 'do &lt;it&gt;', 'No output for this request', 'Old (2 words)'):
            self.assertIn(s, text)

    def test_nothing_to_show(self):
        os.makedirs(self.tmp + '/old')
        code, _, err = self.call(side_by_side.main, self.tmp + '/p.html', 'Old', self.tmp + '/old', 'New', self.tmp + '/missing')
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(self.tmp + '/p.html'))


if __name__ == '__main__':
    unittest.main()
