#!/usr/bin/env python3
"""Does a skill start by itself? Sends requests to real, read-only Claude Code sessions
in an empty project that holds the draft, and reports in which ones the skill was loaded.

  start_check.py --skill DRAFT_DIR --requests requests.txt --model MODEL
                 [--with OTHER_SKILL_DIR ...] [--files DIR]

requests.txt has one request per line: "yes: write up this call" (the skill should start)
or "no: write an agenda" (it should not). --with adds skills it could be confused with.
--files holds the files the requests need. If one is missing, the agent may try another skill.

Exit code: 0 all as wanted, 1 some not, 2 the check itself did not work.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

# Only the settings that say how to sign in. They name a command or a model, never a secret.
SIGN_IN = ('awsCredentialExport', 'awsAuthRefresh', 'gcpAuthRefresh', 'apiKeyHelper', 'modelOverrides')


def read_requests(text):
    """[(should_start, request)], or ValueError for a line in another form."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        m = re.match(r'\s*(yes|no)\s*:\s*(\S.*)', line, re.I)
        if not m:
            raise ValueError(f'line {n} does not start with "yes:" or "no:"')
        out.append((m[1].lower() == 'yes', m[2].strip()))
    if not out:
        raise ValueError('no requests found')
    return out


def skill_name(folder):
    with open(os.path.join(folder, 'SKILL.md'), encoding='utf-8') as f:
        m = re.search(r'^name:\s*["\']?([\w-]+)', f.read(), re.M)
    if not m:
        raise ValueError(f'{folder}/SKILL.md has no name')
    return m[1]


def loaded_skills(event):
    """Names of the skills that this event of the session starts. A skill file that was only opened
    is no start (the agent may just be reading about it), so it is listed as "file of NAME"."""
    out = []
    if event.get('type') != 'assistant':
        return out
    for c in event.get('message', {}).get('content', []):
        if not isinstance(c, dict) or c.get('type') != 'tool_use':
            continue
        given = c.get('input') or {}
        if c.get('name') == 'Skill':
            out.append(str(given.get('skill', '')).split(':')[-1])
        elif c.get('name') == 'Read' and str(given.get('file_path', '')).endswith('/SKILL.md'):
            out.append('file of ' + given['file_path'].split('/')[-2])
    return out


def sign_in_settings(home):
    try:
        with open(os.path.join(home, '.claude', 'settings.json'), encoding='utf-8') as f:
            return {k: v for k, v in json.load(f).items() if k in SIGN_IN}
    except (OSError, ValueError):
        return {}


def ask(request, name, project, args, settings):
    """'started ...', 'not started ...' or 'failed: why' for one request in one session."""
    # project settings only: a copy of the skill in the home folder would hide the draft
    cmd = [args.claude, '-p', '--model', args.model, '--output-format', 'stream-json', '--verbose',
           '--setting-sources', 'project', '--settings', json.dumps(settings), '--strict-mcp-config',
           '--tools', 'Skill,Read,Glob,Grep', '--max-budget-usd', str(args.budget)]
    env = {k: v for k, v in os.environ.items() if k != 'CLAUDECODE'}
    p = subprocess.Popen(cmd, cwd=project, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    late = threading.Event()

    def stop():
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):  # macOS: PermissionError if it has already ended
            pass

    timer = threading.Timer(args.timeout, lambda: (late.set(), stop()))
    timer.start()
    result, others = None, []
    try:
        try:
            p.stdin.write(request)
            p.stdin.close()
        except BrokenPipeError:
            pass
        for line in p.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            for s in loaded_skills(event):
                if s == name:
                    return 'started' + (f' after {", ".join(others)}' if others else '')
                others.append(s)
            if event.get('type') == 'result':
                result = event
    finally:
        timer.cancel()
        stop()
        p.wait()
        p.stdout.close()
    if late.is_set() and not result:
        return f'failed: no answer in {args.timeout} s (sign-in?)'
    if not result or result.get('is_error') or result.get('subtype') != 'success':
        return f'failed: {(result or {}).get("subtype", "the session ended without a result")}'
    return 'not started' + (f' (but {", ".join(others)})' if others else '')


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--skill', required=True)
    a.add_argument('--requests', required=True)
    a.add_argument('--model', required=True, help='the model that will run the skill')
    a.add_argument('--with', dest='others', nargs='*', default=[])
    a.add_argument('--files')
    a.add_argument('--timeout', type=int, default=120, help='seconds per request')
    a.add_argument('--budget', type=float, default=0.5, help='most dollars per request')
    a.add_argument('--jobs', type=int, default=6)
    a.add_argument('--claude', default='claude')
    args = a.parse_args(argv)
    try:
        with open(args.requests, encoding='utf-8') as f:
            requests = read_requests(f.read())
        name = skill_name(args.skill)
        if not shutil.which(args.claude):
            raise ValueError(f'the command "{args.claude}" was not found')
        project = tempfile.mkdtemp(prefix='start-check-')
    except (OSError, ValueError) as e:
        print(f'The check did not run: {e}', file=sys.stderr)
        return 2
    try:
        if args.files:
            shutil.copytree(args.files, project, dirs_exist_ok=True)
        for d in [args.skill, *args.others]:
            shutil.copytree(d, os.path.join(project, '.claude', 'skills', skill_name(d)), dirs_exist_ok=True)
        settings = sign_in_settings(os.path.expanduser('~'))
        run = lambda r: ask(r[1], name, project, args, settings)
        first = run(requests[0])  # alone: if sign-in is broken, stop here
        if first.startswith('failed'):
            print(f'The check did not work: {first}', file=sys.stderr)
            return 2
        with ThreadPoolExecutor(max(1, args.jobs)) as pool:
            got = [first, *pool.map(run, requests[1:])]
    except (OSError, ValueError) as e:
        print(f'The check did not run: {e}', file=sys.stderr)
        return 2
    finally:
        shutil.rmtree(project, ignore_errors=True)
    right = failed = 0
    for (want, request), g in zip(requests, got):
        bad = g.startswith('failed')
        ok = not bad and g.startswith('started') == want
        right += ok
        failed += bad
        print(f'{"FAILED" if bad else "ok    " if ok else "WRONG "} wanted {"start" if want else "no start"}, {g}: {request[:70]}')
    print(f'{name}: {right} of {len(requests)} as wanted' + (f', {failed} failed and prove nothing' if failed else ''))
    return 2 if failed else 0 if right == len(requests) else 1


if __name__ == '__main__':
    sys.exit(main())
