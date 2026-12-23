"""Shared test helpers: load the script as a module, build temp files, run the CLI."""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# A tiny made-up standard in the official CSV layout. It is not the real ASVS text.
CSV = (
    'chapter_id,chapter_name,section_id,section_name,req_id,req_description,L\n'
    'V1,Alpha,V1.1,A one,V1.1.1,"Verify that alpha one, with a comma.",1\n'
    'V1,Alpha,V1.1,A one,V1.1.2,Verify that alpha two.,2\n'
    'V1,Alpha,V1.2,A two,V1.2.1,Verify that alpha three.,3\n'
    'V2,Beta,V2.1,B one,V2.1.1,Verify that beta one.,1\n'
    'V10,Kappa,V10.1,K one,V10.1.1,Verify that kappa one.,2\n'
)


def load(name):
    """Import scripts/<name>.py by path (works under `python3 -I`)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(script, *args):
    """Run scripts/<script>.py in isolated mode; return (exit code, stdout, stderr).

    Under coverage_report.py (ASVS_IN_PROCESS=1) the script runs in this process
    instead, so its lines can be traced."""
    if os.environ.get('ASVS_IN_PROCESS') == '1':
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = load(script).main(list(args)) or 0
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
        return code, out.getvalue(), err.getvalue()
    p = subprocess.run([sys.executable, '-I', os.path.join(SCRIPTS, script + '.py'), *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class TempDir(unittest.TestCase):
    """A test case with a fresh temp directory and file helpers."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='asvs-test-')
        self.addCleanup(shutil.rmtree, self.root, True)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def write(self, rel, body):
        p = self.path(rel)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(body if isinstance(body, str) else json.dumps(body))
        return p

    def read_json(self, rel):
        with open(self.path(rel), encoding='utf-8') as fh:
            return json.load(fh)
