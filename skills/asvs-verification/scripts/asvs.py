#!/usr/bin/env python3
"""Build an ASVS checklist and check a finished ASVS verification report.

Python 3.8+ standard library only. Reads the official OWASP ASVS release file
(the CSV or the ".flat.json" export). Writes nothing except the --out and --tables files.

Usage:
  python3 -I asvs.py checklist STANDARD --level N [--chapter V1 ...] [--version X.Y.Z] [--out REPORT.json] [--quiet]
  python3 -I asvs.py check REPORT.json --standard STANDARD [--tables TABLES.md]

checklist  prints the requirements in scope (level N and below), grouped by
           chapter. With --out, it also writes a report skeleton with one item
           per requirement, each with verdict "todo". It never overwrites a file.
check      checks a filled report against the same standard file. It prints one
           FAIL line per problem and exits 1, or prints OK, the counts and the
           result and exits 0. With --tables and no problems, it also writes the
           full tables to a new Markdown file. It never overwrites a file.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys

VERDICTS = ['pass', 'fail', 'not-applicable', 'not-verified']
EVIDENCE = ['observed', 'read', 'inferred']
PROOF = {'observed', 'read'}
NEEDS = {
    'pass': ['evidence', 'locations', 'note'],
    'fail': ['evidence', 'locations', 'note', 'fix'],
    'not-applicable': ['note'],
    'not-verified': ['note', 'to_verify'],
}
LOCATION = re.compile(r'^[^\s:][^:]*:\d+(?:-\d+)?$')
VERSION_IN_NAME = re.compile(r'(\d+\.\d+\.\d+)')
# OWASP's moving "latest" build has the same file name as the release, but marks each changed text like this.
PRE_RELEASE = re.compile(r'\[P:[A-Z]')
SENSITIVE = [
    ('private key', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),
    ('signed token', re.compile(r'\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}')),
    # A long token that mixes upper case, lower case and digits, the shape most generated keys share.
    ('long random-looking key', re.compile(r'(?<![\w+/-])(?=[\w+/-]*[A-Z])(?=[\w+/-]*[a-z])(?=[\w+/-]*\d)'
                                           r'[\w+/-]{32,}={0,2}(?![\w+/-])')),
    ('credential value', re.compile(r'(?i)\b(?:password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\'"]?'
                                    r'[^\s\'"<${\[][^\s\'"]{7,}')),
    ('email address', re.compile(r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b')),
    ('URL', re.compile(r'(?i)\b[a-z][a-z0-9+.-]*://\S+')),
    ('IP address', re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])')),
]
# File paths the report must cite (`dir/File.ext`, `dir/File:12`). Removed before the key check only,
# because a long path mixes cases and digits just like a key. Keys hold no dots and no `:line`.
PATH_TOKEN = re.compile(r'[^\s:]*/[^\s:]*(?:\.\w+|:\d+(?:-\d+)?)[^\s]*|[^\s:]+:\d+(?:-\d+)?')


def sensitive(value):
    """Yield the name of each sensitive pattern found in one string."""
    for name, pattern in SENSITIVE:
        target = PATH_TOKEN.sub(' ', value) if name == 'long random-looking key' else value
        if pattern.search(target):
            yield name


class Error(Exception):
    pass


def text(v):
    return isinstance(v, str) and v.strip() != ''


def sha256(path):
    h = hashlib.sha256()
    try:
        with open(path, 'rb') as fh:
            for block in iter(lambda: fh.read(65536), b''):
                h.update(block)
    except OSError as e:
        raise Error(f'cannot read standard {path}: {e}')
    return h.hexdigest()


def load_standard(path):
    """Return the requirements as a list of dicts: chapter_id, chapter_name, section, req_id, level, description."""
    try:
        with open(path, encoding='utf-8-sig') as fh:
            if path.lower().endswith('.json'):
                data = json.load(fh)
                rows = data.get('requirements') if isinstance(data, dict) else data
            else:
                rows = list(csv.DictReader(fh))
    except (OSError, ValueError) as e:
        raise Error(f'cannot read standard {path}: {e}')
    if not isinstance(rows, list) or not rows:
        raise Error(f'{path}: no requirements found (use the CSV or the .flat.json release file)')
    out = []
    for n, r in enumerate(rows, 1):
        if not isinstance(r, dict) or not all(text(r.get(k)) for k in ('chapter_id', 'req_id', 'L')):
            raise Error(f'{path}: row {n} lacks chapter_id, req_id or L (use the CSV or the .flat.json release file)')
        try:
            level = int(r['L'])
        except ValueError:
            raise Error(f'{path}: row {n} has level {r["L"]!r}, expected 1, 2 or 3')
        if PRE_RELEASE.search(r.get('req_description') or ''):
            raise Error(f'{path}: row {n} carries a pre-release mark; use the file from a numbered release instead')
        out.append({'chapter_id': r['chapter_id'].strip(), 'chapter_name': (r.get('chapter_name') or '').strip(),
                    'section': (r.get('section_name') or '').strip(),
                    'req_id': r['req_id'].strip(), 'level': level,
                    'description': (r.get('req_description') or '').strip()})
    return out


def in_scope(reqs, level, chapters):
    return [r for r in reqs if r['level'] <= level and (not chapters or r['chapter_id'] in chapters)]


def cite(version, req_id):
    """ASVS citation form, e.g. v5.0.0-1.2.5."""
    return f'v{version}-{req_id[1:] if req_id.startswith("V") else req_id}'


def cmd_checklist(a):
    if a.level not in (1, 2, 3):
        raise Error('--level must be 1, 2 or 3')
    version = a.version
    if not version:
        m = VERSION_IN_NAME.search(os.path.basename(a.standard))
        if not m:
            raise Error('cannot read the ASVS version from the file name; pass --version')
        version = m.group(1)
    reqs = load_standard(a.standard)
    known = {r['chapter_id'] for r in reqs}
    chapters = a.chapter or []
    unknown = [c for c in chapters if c not in known]
    if unknown:
        raise Error(f'unknown chapter(s): {", ".join(unknown)}')
    scope = in_scope(reqs, a.level, chapters)
    last = None
    for r in [] if a.quiet else scope:
        if r['chapter_id'] != last:
            print(f'\n## {r["chapter_id"]} {r["chapter_name"]}')
            last = r['chapter_id']
        print(f'- [ ] {cite(version, r["req_id"])} (L{r["level"]}) {r["description"]}')
    print(f'\n{len(scope)} requirements in scope (ASVS {version}, level {a.level}'
          f'{", chapters " + ", ".join(chapters) if chapters else ", all chapters"}).')
    if a.out:
        if os.path.exists(a.out):
            raise Error(f'{a.out} already exists; not overwriting it')
        report = {
            'asvs_version': version,
            'source_file': os.path.basename(a.standard),
            'source_sha256': sha256(a.standard),
            'level': a.level,
            'chapters': chapters,
            'scope': '',
            'items': [{'id': r['req_id'], 'level': r['level'], 'verdict': 'todo', 'evidence': '',
                       'locations': [], 'note': ''} for r in scope],
        }
        try:
            with open(a.out, 'x', encoding='utf-8') as fh:
                json.dump(report, fh, indent=2)
                fh.write('\n')
        except OSError as e:
            raise Error(f'cannot write {a.out}: {e}')
        print(f'wrote {a.out}')
    return 0


def strings(value, path='report'):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(v, f'{path}.{k}')
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from strings(v, f'{path}[{i}]')


def check_report(report, standard_path):
    fails = []
    if not isinstance(report, dict):
        return ['report must be a JSON object'], []
    for field in ('asvs_version', 'source_sha256', 'scope'):
        if not text(report.get(field)):
            fails.append(f'missing or empty "{field}"')
    level = report.get('level')
    if level not in (1, 2, 3):
        fails.append('"level" must be 1, 2 or 3')
        level = 3
    chapters = report.get('chapters') or []
    if not isinstance(chapters, list):
        fails.append('"chapters" must be a list')
        chapters = []
    if text(report.get('source_sha256')) and report['source_sha256'] != sha256(standard_path):
        fails.append('"source_sha256" does not match the standard file: the report was built from another file')
    reqs = load_standard(standard_path)
    by_id = {r['req_id']: r for r in reqs}
    expected = {r['req_id'] for r in in_scope(reqs, level, chapters)}
    items = report.get('items')
    if not isinstance(items, list):
        return fails + ['"items" must be a list'], []
    seen = set()
    for n, it in enumerate(items, 1):
        if not isinstance(it, dict):
            fails.append(f'item {n}: must be an object')
            continue
        rid = it.get('id')
        label = f'item {rid}' if text(rid) else f'item {n}'
        if rid not in by_id:
            fails.append(f'{label}: not a requirement in the standard file')
            continue
        if rid in seen:
            fails.append(f'{label}: duplicate id')
        seen.add(rid)
        if rid not in expected:
            fails.append(f'{label}: outside the scope (level {level}'
                         f'{", chapters " + ", ".join(chapters) if chapters else ""})')
        if it.get('level') != by_id[rid]['level']:
            fails.append(f'{label}: "level" is {it.get("level")!r}, the standard says {by_id[rid]["level"]}')
        verdict = it.get('verdict')
        if verdict == 'todo':
            fails.append(f'{label}: verdict not decided yet ("todo")')
            continue
        if verdict not in NEEDS:
            fails.append(f'{label}: verdict must be one of {", ".join(VERDICTS)}')
            continue
        for field in NEEDS[verdict]:
            if field == 'locations':
                if not isinstance(it.get('locations'), list) or not it['locations']:
                    fails.append(f'{label}: a {verdict} needs at least one location')
            elif not text(it.get(field)):
                fails.append(f'{label}: missing or empty "{field}"')
        locs = it.get('locations', [])
        if not isinstance(locs, list):
            fails.append(f'{label}: "locations" must be a list')
            locs = []
        for loc in locs:
            if not (text(loc) and LOCATION.match(loc)):
                fails.append(f'{label}: location must look like path:line, got {loc!r}')
        ev = it.get('evidence')
        if text(ev) and ev not in EVIDENCE:
            fails.append(f'{label}: evidence must be one of {", ".join(EVIDENCE)}')
        elif verdict in ('pass', 'fail') and text(ev) and ev not in PROOF:
            fails.append(f'{label}: a {verdict} needs evidence "observed" or "read"; '
                         f'with "{ev}" evidence, use not-verified')
    for rid in sorted(expected - seen, key=lambda r: [int(x) for x in re.findall(r'\d+', r)]):
        fails.append(f'item {rid}: in scope but missing from the report')
    for where, value in strings(report):
        if where.endswith('.source_file'):
            continue
        for name in sensitive(value):
            fails.append(f'{where}: looks like it holds a {name}; remove it or write [REDACTED]')
    return fails, reqs


def cell(v):
    if isinstance(v, list):
        v = ', '.join(v)
    return str(v or '').replace('|', '\\|').replace('\n', ' ').strip()


def summary(report):
    """Return the count of each verdict and the result line that follows from them."""
    level, chapters, items = report['level'], report.get('chapters') or [], report['items']
    count = {v: sum(1 for i in items if i['verdict'] == v) for v in VERDICTS}
    if count['fail']:
        # One failed requirement settles it, even when only some chapters were checked.
        lowest = min(i['level'] for i in items if i['verdict'] == 'fail')
        result = f'does not meet level {level} ({count["fail"]} failed)'
        if lowest < level:
            result += f'; it does not meet level {lowest} either'
        if chapters:
            result += '; partial review, so other chapters may hold more'
    elif chapters:
        result = 'partial review: nothing failed in these chapters, which does not show that the level is met'
    elif count['not-verified']:
        result = f'level {level} not shown ({count["not-verified"]} not verified)'
    else:
        result = f'meets level {level} for the scope'
    return count, result


def markdown(report, reqs):
    version, level = report['asvs_version'], report['level']
    chapters = report.get('chapters') or []
    names, topics = {}, {}
    for r in reqs:
        topics['V' + r['req_id'].lstrip('V')] = r['section']
        names.setdefault(r['chapter_id'], r['chapter_name'])
    items = report['items']
    count, result = summary(report)
    lines = ['**Confidential.** This can show open security gaps. Give it only to the people who fix them.', '',
             f'**Standard:** OWASP ASVS {version}, level {level}'
             f'{", chapters " + ", ".join(chapters) if chapters else ", all chapters"}  ',
             f'**Scope:** {cell(report["scope"])}  ',
             f'**Requirements:** {len(items)} — {count["pass"]} pass, {count["fail"]} fail, '
             f'{count["not-applicable"]} not applicable, {count["not-verified"]} not verified  ']
    lines += [f'**Result:** {result}', '']

    def order(i):
        return (i['level'], [int(x) for x in re.findall(r'\d+', i['id'])])

    lines += ['### By chapter', '', '| Chapter | Pass | Fail | Not applicable | Not verified |',
              '|---|---|---|---|---|']
    seen = []
    for i in items:
        ch = i['id'].split('.')[0]
        if ch not in seen:
            seen.append(ch)
    for ch in sorted(seen, key=lambda c: int(c[1:]) if c[1:].isdigit() else 0):
        group = [i for i in items if i['id'].split('.')[0] == ch]
        c = [sum(1 for i in group if i['verdict'] == v) for v in VERDICTS]
        lines.append(f'| {ch} {cell(names.get(ch))} | {c[0]} | {c[1]} | {c[2]} | {c[3]} |')

    sections = [
        ('Failed', 'fail', '| Requirement | Level | Where | Gap | Fix |',
         lambda i: [cell(i['locations']), cell(i['note']), cell(i['fix'])]),
        ('Not verified', 'not-verified', '| Requirement | Level | Why not | What would settle it |',
         lambda i: [cell(i['note']), cell(i['to_verify'])]),
        ('Not applicable', 'not-applicable', '| Requirement | Level | Reason |',
         lambda i: [cell(i['note'])]),
        ('Passed', 'pass', '| Requirement | Level | Where | Basis |',
         lambda i: [cell(i['locations']), cell(i['note'])]),
    ]
    for title, verdict, header, cols in sections:
        group = sorted((i for i in items if i['verdict'] == verdict), key=order)
        lines += ['', f'### {title} ({len(group)})', '']
        if not group:
            lines.append('None.')
            continue
        lines += [header, '|' + '---|' * (header.count('|') - 1)]
        for i in group:
            lines.append('| ' + ' | '.join([f'{cite(version, i["id"])} {cell(topics.get(i["id"]))}'.strip(), f'L{i["level"]}'] + cols(i)) + ' |')
    lines += ['', f'Requirement IDs refer to OWASP ASVS {version} (CC BY-SA 4.0).']
    return '\n'.join(lines)


def cmd_check(a):
    try:
        with open(a.report, encoding='utf-8') as fh:
            report = json.load(fh)
    except (OSError, ValueError) as e:
        raise Error(f'cannot read report {a.report}: {e}')
    fails, reqs = check_report(report, a.standard)
    if fails:
        for f in fails:
            print(f'FAIL {f}')
        return 1
    count, result = summary(report)
    if a.tables:
        try:
            with open(a.tables, 'x', encoding='utf-8') as fh:
                fh.write(markdown(report, reqs) + '\n')
        except OSError as e:
            raise Error(f'cannot write {a.tables}: {e}')
    print('OK')
    print(', '.join(f'{count[v]} {v}' for v in VERDICTS))
    print(f'Result: {result}')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('checklist', help='print the requirements in scope; optionally write a report skeleton')
    c.add_argument('standard', help='official ASVS release file (.csv or .flat.json)')
    c.add_argument('--level', type=int, required=True, help='1, 2 or 3; lower levels are included')
    c.add_argument('--chapter', action='append', help='limit to a chapter, e.g. V6 (repeatable); a partial review')
    c.add_argument('--version', help='ASVS version, when the file name does not hold it')
    c.add_argument('--out', help='write a report skeleton here (never overwrites)')
    c.add_argument('--quiet', action='store_true', help='print only the count, not the requirements')
    k = sub.add_parser('check', help='check a filled report; optionally write its tables')
    k.add_argument('report')
    k.add_argument('--standard', required=True, help='the same release file the checklist was built from')
    k.add_argument('--tables', help='write the full tables to this new Markdown file (never overwrites)')
    a = ap.parse_args(argv)
    try:
        return cmd_checklist(a) if a.cmd == 'checklist' else cmd_check(a)
    except Error as e:
        print(f'error: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
