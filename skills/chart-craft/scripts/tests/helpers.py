"""Shared test helpers: load the script as a module, write temp files, run the CLI."""
import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    """Import scripts/<name>.py by path (works under `python3 -I`)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(script, *args):
    """Run scripts/<script>.py in isolated mode; return (exit code, stdout, stderr).

    Under coverage_report.py (CCR_IN_PROCESS=1) the script runs in this process
    instead, so its lines can be traced."""
    if os.environ.get('CCR_IN_PROCESS') == '1':
        out, err = io.StringIO(), io.StringIO()
        old_argv = sys.argv
        sys.argv = [os.path.join(SCRIPTS, script + '.py'), *args]
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = load(script).main() or 0
        finally:
            sys.argv = old_argv
        return code, out.getvalue(), err.getvalue()
    p = subprocess.run([sys.executable, '-I', os.path.join(SCRIPTS, script + '.py'), *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class TempDir(unittest.TestCase):
    """A test case with a fresh temp directory and a `write` helper."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='chart-craft-test-')
        self.addCleanup(shutil.rmtree, self.root, True)

    def write(self, name, text):
        path = os.path.join(self.root, name)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)
        return path
