#!/usr/bin/env python3
"""One page with the outputs of two or more versions next to each other, word for word.

  side_by_side.py PAGE.html "Old version" old/ "New version" new/ [--requests requests/]

Outputs with the same file name (without the ending) belong together. A missing one is shown as missing.
"""
import argparse
import html
import os
import sys

STYLE = '''body{font:16px/1.5 system-ui,sans-serif;margin:0 auto;padding:16px;max-width:1400px}
.r{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:12px}
.r>div{border:1px solid #8886;border-radius:6px;padding:0 12px;min-width:0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}:root{color-scheme:light dark}'''


def texts(folder):
    out = {}
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if os.path.isfile(p) and not f.startswith('.'):
            key = os.path.splitext(f)[0]
            if key in out:
                raise ValueError(f'{folder} has two files named {key}')
            with open(p, encoding='utf-8', errors='replace') as h:
                out[key] = h.read()
    return out


def page(versions, requests):
    e = html.escape
    parts = [f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<title>Side by side</title><style>{STYLE}</style><h1>Side by side</h1>']
    for key in sorted({k for _, t in versions for k in t}):
        parts.append(f'<h2>{e(key)}</h2>')
        if key in requests:
            parts.append(f'<details open><summary>Request</summary><pre>{e(requests[key])}</pre></details>')
        parts.append('<div class="r">')
        for label, t in versions:
            body = f'<pre>{e(t[key])}</pre>' if key in t else '<p><em>No output for this request.</em></p>'
            words = f' ({len(t[key].split())} words)' if key in t else ''
            parts.append(f'<div><h3>{e(label)}{words}</h3>{body}</div>')
        parts.append('</div>')
    return '\n'.join(parts)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('page')
    a.add_argument('versions', nargs='+', metavar='LABEL FOLDER')
    a.add_argument('--requests')
    args = a.parse_args(argv)
    v = args.versions
    if len(v) < 4 or len(v) % 2:
        a.error('give a label and a folder for each of two or more versions')
    try:
        versions = [(v[i], texts(v[i + 1])) for i in range(0, len(v), 2)]
        if not any(t for _, t in versions):
            raise ValueError('the folders hold no outputs')
        text = page(versions, texts(args.requests) if args.requests else {})
        with open(args.page, 'w', encoding='utf-8') as f:
            f.write(text)
    except (OSError, ValueError) as e:
        print(f'No page written: {e}', file=sys.stderr)
        return 2
    print(f'Wrote {args.page}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
