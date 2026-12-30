#!/usr/bin/env python3
"""Report where one feature's time went, from its Claude Code or Kiro transcripts.

Read-only. Python 3.8+ standard library only.

Usage:
  python3 -I -B time-report.py PROJECTS_DIR --feature NAME [--now] [--session ID]... [--idle 5] [--json]

PROJECTS_DIR is a Claude Code projects folder (~/.claude/projects/<slug>/), or
a Kiro sessions folder (~/.kiro/sessions/ or one ~/.kiro/sessions/<hash>/).
A folder with <session>.jsonl files is Claude Code; else its
sess_*/messages.jsonl files (also one folder down) are Kiro main sessions, and
each session's sub-executions/*.jsonl files are its subagents. In Kiro, only
assistant "Say" text counts as assistant text.
The script reads the log lines that skills write as plain text:

  [skill-log] skill=<name> event=<start|end> [step=<s>] [task=<id>] [round=<n>] [feature=<f>]

A line counts only in an assistant text part, on a line of its own, outside
a fenced code block. One leading list marker ("- " or "* ") and one pair of
backticks around the whole line are stripped first. A value holding "<" or
"|" (a format example) makes the line a bad line.

1. Each main session with a feature=NAME line has its own window, from its
   first to its last such line. Elapsed time runs from the first window's
   start to the last window's end. With --now, a window goes on after its last
   line, to the last event of the session, or to the start of another feature
   in it: a forgotten line then costs only the split by step, not the total.
   --session ID adds a main session that has no such line, from the feature's
   first line on, with the same end.
2. Transcripts: those main sessions (the sergeant), plus each
   <session>/subagents/agent-*.jsonl with any event in the window of its
   session (so a subagent resumed into the window counts). Busy time is
   clipped to the session's window. A main session drops its log lines outside
   the window; a subagent pairs its full log and reports only the spans that
   overlap the window, so they keep their real start and end. A span it opened
   before the window and never ended closes at its last event before the
   window. A subagent's role comes from its first such span, or its first
   span overall if none. Stray ends count only inside the window.
3. A start opens a span; an end closes the newest open span with the same
   skill and step, and the same feature, task and round where both lines
   carry them. The main sessions pair as one stream, in time order, so a gate
   answered after a resume still pairs. Time goes to the innermost open span
   (exclusive time); develop and audit round totals are inclusive.
4. Only gaps of up to --idle minutes between events count as working time,
   so a long tool call (a likely permission wait) drops out.
5. A start with no end is flagged unclosed. It closes at the first of: the
   end of a span opened before it, the next start with the same skill, step,
   feature, task and round, or the last event (the window end for a main
   session). An end with no start is a stray end.
6. Tokens: each model call (the first record of each message.id in a
   transcript) inside the window is charged to the spans open at its time,
   with the same spans as time: the innermost gets it (exclusive), and round
   totals include it (inclusive). A call with no open span goes to the
   "(no span)" row of its role. A call counts even in an idle gap. Est. cost
   uses the list prices in PRICES; a model not in the table shows tokens only.
7. Kiro credits replace tokens and Est. cost. Each rise of a creditSplit
   running total is one model call: a rise of `main` is charged like a
   sergeant call; a rise of `delegated` goes to the subagent with the nearest
   assistant record (an exact tie splits it evenly; with no subagent, to the
   "(no span)" row of role other) and is charged like that subagent's call.
   A rise is written just before its call's first record, so its call's time
   is that of the nearest assistant record in its transcript (the rise's own
   time when none is within SNAP seconds). Rises of `auxiliary` count in the total and in
   an "(auxiliary)" row. As a check, each session's usage_summary credits are
   added up and compared with main + delegated as they stood at its last
   usage_summary (a turn's summary is written only when the turn ends).

Exit codes: 0 report printed, 1 no log line has the feature, 2 no such folder or session.
"""
import argparse
import bisect
import glob
import json
import os
import re
import sys
from collections import namedtuple
from datetime import datetime, timezone

LOG = re.compile(r'^\[skill-log\](\s+[^\s=]+=\S+)+$')
FENCE = re.compile(r'^(`{3,}|~{3,})(.*)$')
KNOWN = ('skill', 'event', 'step', 'task', 'round', 'feature')
IDENTITY = ('feature', 'task', 'round')
# The squads' briefs write these step words and the `gate-` prefix; renaming one there breaks
# this report. The first line of a pass names its role (role_of reads the first span's step).
ROLES = {'develop': 'developer', 'audit': 'auditor', 'structure-audit': 'structure auditor'}
ROUND_STEPS = ('develop', 'audit')
# One log line in a stream: its time, its fields, when to close it if it never ends, and its transcript.
Log = namedtuple('Log', 'time fields close path', defaults=(None,))
# One model call: its first record's time, its model id and its usage dict.
Call = namedtuple('Call', 'time model usage')
TOKEN_KINDS = ('input', 'cache_write_5m', 'cache_write_1h', 'cache_read', 'output')
# List prices in US dollars per million tokens, as of 2026-12: (input, output, cache read).
# Cache writes cost 1.25x input (5 minutes) or 2x input (1 hour); fast mode doubles a call's cost.
# Haiku 5.5 charges more for prompts over 100K tokens; this table uses its base tier.
PRICES = {
    'claude-fable-5-2': (8, 40, 0.20), 'claude-mythos-5-2': (8, 40, 0.20),
    'claude-fable-5-1': (10, 50, 0.25), 'claude-mythos-5-1': (10, 50, 0.25),
    'claude-fable-5': (10, 50, 1.00),
    'claude-opus-5-6': (4, 20, 0.20), 'claude-opus-5-5': (4, 20, 0.20),
    'claude-opus-5': (5, 25, 0.50), 'claude-opus-4-8': (5, 25, 0.50), 'claude-opus-4-7': (5, 25, 0.50),
    'claude-opus-4-6': (5, 25, 0.50),
    'claude-sonnet-5-6': (2, 10, 0.10), 'claude-sonnet-5-5': (2, 10, 0.10),
    'claude-sonnet-5': (2, 10, 0.20),
    'claude-sonnet-4-6': (3, 15, 0.30),
    'claude-haiku-5-5': (0.10, 0.50, 0.01),
    'claude-haiku-4-5': (1, 5, 0.10),
}
# After a PRICES key, a '-' and a 1-2 digit part is a newer version (claude-opus-5-7), not a date.
VERSION = re.compile(r'-\d{1,2}([-@\[:]|$)')
# The running totals in a Kiro creditSplit record.
SPLIT = ('main', 'delegated', 'auxiliary')
# Seconds: a credit rise takes the time of an assistant record only this near (4,975 rises seen: all under 0.01 s).
SNAP = 1.0


def log_lines(text):
    """Return (fields of each log line in text, count of malformed log lines)."""
    found, bad, fence = [], 0, None
    for line in text.splitlines():
        s = line.strip()
        m = FENCE.match(s)
        if m and fence is None and not (m.group(1)[0] == '`' and '`' in m.group(2)):
            fence = m.group(1)  # opens; a one-line ```code``` does not
            continue
        if m and fence and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip():
            fence = None  # closes only on the same kind, at least as long
            continue
        if fence:
            continue
        s = s[2:].lstrip() if s[:2] in ('- ', '* ') else s
        s = s[1:-1].strip() if len(s) > 1 and s[0] == s[-1] == '`' else s
        if not s.startswith('[skill-log]'):
            continue
        fields = dict(tok.split('=', 1) for tok in s.split()[1:]) if LOG.match(s) else {}
        if (fields.get('skill') and fields.get('event') in ('start', 'end') and
                not any('<' in v or '|' in v for v in fields.values())):
            found.append(fields)
        else:
            bad += 1
    return found, bad


def stamp(rec):
    """The record's timestamp in epoch seconds, or None."""
    try:
        return datetime.fromisoformat(rec['timestamp'].replace('Z', '+00:00')).timestamp()
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


def texts(rec):
    """The assistant text parts of one record (never tool inputs or results)."""
    msg = rec.get('message')
    payload = rec.get('payload')
    if msg is None and isinstance(payload, dict):  # Kiro: only Say text (not Reasoning, tools or sub_agent_*)
        text = payload.get('content')
        ok = payload.get('type') == 'assistant' and payload.get('operationType') == 'Say' and isinstance(text, str)
        return [text] if ok else []
    content = msg.get('content') if rec.get('type') == 'assistant' and isinstance(msg, dict) else None
    if isinstance(content, str):
        return [content]
    if not isinstance(content, list):
        return []
    return [p['text'] for p in content
            if isinstance(p, dict) and p.get('type') == 'text' and isinstance(p.get('text'), str)]


def bump(counts, key, n=1):
    counts[key] = counts.get(key, 0) + n


def new_call(rec, seen):
    """The Call of an assistant record whose message.id is not in seen (then added), or None."""
    msg = rec.get('message')
    if rec.get('type') != 'assistant' or not isinstance(msg, dict):
        return None
    mid, usage = msg.get('id'), msg.get('usage')
    if not isinstance(mid, str) or not mid or mid in seen or not isinstance(usage, dict) or \
            msg.get('model') == '<synthetic>':
        return None
    seen.add(mid)
    return Call(stamp(rec), msg.get('model'), usage)


def read(path, marked_only=False, calls=None):
    """Parse one transcript: (sorted event times, [(time, fields)], skipped counts).

    marked_only reads only lines holding '[skill-log]' (a fast scan for the window).
    A calls list, when given, gets the transcript's model calls, one per message.id."""
    times, logs, skipped, seen = [], [], {}, set()
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            if (marked_only and '[skill-log]' not in raw) or not raw.strip():
                continue
            try:
                rec = json.loads(raw)
            except ValueError:
                bump(skipped, 'bad json')
                continue
            t = stamp(rec) if isinstance(rec, dict) else None
            if t is None:
                if isinstance(rec, dict) and rec.get('type') in ('user', 'assistant'):
                    bump(skipped, 'no timestamp')
                continue
            times.append(t)
            call = new_call(rec, seen) if calls is not None else None
            if call:
                calls.append(call)
            for text in texts(rec):
                found, bad = log_lines(text)
                logs.extend((t, f) for f in found)
                if bad:
                    bump(skipped, 'bad log line', bad)
    times.sort()
    return times, logs, skipped


def first_time(path):
    """The timestamp of the first event in a transcript, or None."""
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            t = stamp(rec) if isinstance(rec, dict) else None
            if t is not None:
                return t
    return None


def number(v):
    """v when it is an int or float (not a bool), else None."""
    return v if type(v) in (int, float) else None


def kiro_credits(path):
    """The credits of one Kiro main transcript: (main Calls, delegated, auxiliary, (turn sum, running total)).

    Each rise of a creditSplit running total is one model call, at the record's time: the main
    rises are Call(time, None, credits); the delegated and auxiliary rises are (time, credits).
    The first value rises from 0; a value that falls or is not a number is no rise. The check is
    for the whole session: the sum of the usage_summary credits, and main + delegated as they stood
    at the last usage_summary, since a turn's summary comes only at its end (0 when there is no
    summary yet; None when the session has no creditSplit)."""
    rises, last, turn_sum, seen = {k: [] for k in SPLIT}, dict.fromkeys(SPLIT, 0), 0.0, False
    summed = 0  # main + delegated at the last usage_summary (0 before the first one)
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            if 'creditSplit' not in raw and 'usage_summary' not in raw:
                continue
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            p = rec.get('payload') if isinstance(rec, dict) else None
            t = stamp(rec) if isinstance(p, dict) else None
            if t is None:
                continue
            if p.get('type') == 'usage_summary':
                summed = last['main'] + last['delegated']
                if isinstance(p.get('promptTurnSummaries'), list):
                    turn_sum += sum(number(s.get('usage')) or 0 for s in p['promptTurnSummaries']
                                    if isinstance(s, dict) and s.get('unit') == 'credit')
            if p.get('type') != 'session_metadata' or p.get('key') != 'creditSplit' or \
                    not isinstance(p.get('value'), dict):
                continue
            seen = True
            for k in SPLIT:
                v = number(p['value'].get(k))
                if v is not None and v > last[k]:
                    rises[k].append((t, v - last[k]))
                    last[k] = v
    main = [Call(t, None, c) for t, c in rises['main']]
    return main, rises['delegated'], rises['auxiliary'], (turn_sum, summed if seen else None)


def assistant_times(path):
    """The sorted times of a Kiro transcript's assistant records (any operationType)."""
    times = []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            p = rec.get('payload') if isinstance(rec, dict) else None
            t = stamp(rec) if isinstance(p, dict) and p.get('type') == 'assistant' else None
            if t is not None:
                times.append(t)
    return sorted(times)


def nearest(times, t):
    """The time in sorted times nearest to t (the later one on a tie), or None when times is empty."""
    i = bisect.bisect_left(times, t)
    return min(times[max(i - 1, 0):i + 1], key=lambda x: (abs(x - t), -x), default=None)


def at_record(calls, times):
    """The calls, each moved to the time of a record in sorted times: the first one at or after it
    within SNAP, else the nearest one within SNAP, else none (the call keeps its own time).

    A creditSplit rise is written just before the first record of the call it pays for, so the call
    that writes a start line goes to the new span, as with Claude Code, and a rise just after the
    window's last line stays with its own call, after the window. A rise with no record that near
    (such as a failed call's) keeps its own time."""
    moved = []
    for c in calls:
        i = bisect.bisect_left(times, c.time)
        x = times[i] if i < len(times) and times[i] - c.time <= SNAP else nearest(times, c.time)
        moved.append(c._replace(time=x) if x is not None and abs(x - c.time) <= SNAP else c)
    return moved


def assign(delegated, subs):
    """Give each delegated credit rise to the subagent with the nearest assistant record.

    subs maps each subagent path to its sorted assistant times. Returns ({path: [Call]}, [Call]
    with no subagent), each at the rise's time. A rise exactly as near to 2 or more subagents is
    split evenly among them. One sorted list of every subagent's records, one bisect per rise."""
    merged = sorted((t, p) for p, times in subs.items() for t in times)
    keys = [t for t, _ in merged]
    given, none = {p: [] for p in subs}, []
    for t, credits in delegated:
        i = bisect.bisect_left(keys, t)
        best = min((abs(keys[j] - t) for j in (i - 1, i) if 0 <= j < len(keys)), default=None)
        if best is None:
            none.append(Call(t, None, credits))
            continue
        near, j = set(), i - 1  # every subagent with a record exactly that near, on either side
        while j >= 0 and abs(keys[j] - t) == best:
            near.add(merged[j][1])
            j -= 1
        j = i
        while j < len(keys) and abs(keys[j] - t) == best:
            near.add(merged[j][1])
            j += 1
        for p in near:
            given[p].append(Call(t, None, credits / len(near)))
    return given, none


def matches(span, end):
    """An end matches a span with the same skill and step, and the same value of each
    identity field that both lines carry."""
    a = span['fields']
    return ((a['skill'], a.get('step')) == (end['skill'], end.get('step')) and
            all(a[k] == end[k] for k in IDENTITY if k in a and k in end))


def pair(logs, lo=float('-inf'), hi=float('inf')):
    """Pair start and end lines into spans. Returns (spans, count of stray ends in [lo, hi]).

    logs holds Log tuples (time, fields, close, path) in order. Ends pair first: an
    end prefers an open span from its own transcript, then any. Then a span left
    with no end is flagged unclosed and closes at the earliest of: the end of a
    span opened before it (an unclosed one's computed end counts, so a child never
    outlives its parent), the next start with the same skill, step and identity
    fields, and its own close time."""
    logs = [Log(*e) for e in logs]
    spans, open_, stray = [], [], 0
    for i, (t, f, _, path) in enumerate(logs):
        if f['event'] == 'start':
            s = {'fields': f, 'start': t, 'end': None, 'i': i, 'j': None, 'unclosed': False,
                 'exclusive': 0.0, 'inclusive': 0.0, 'path': path, 'close': logs[i].close,
                 'tok_ex': tokens(), 'tok_in': tokens()}
            spans.append(s)
            open_.append(s)
            continue
        match = (next((s for s in reversed(open_) if s['path'] == path and matches(s, f)), None) or
                 next((s for s in reversed(open_) if matches(s, f)), None))
        if match is None:
            stray += lo <= t <= hi
            continue
        match['end'], match['j'] = max(t, match['start']), i
        open_.remove(match)

    def key(s):
        return [s['fields'].get(k) for k in ('skill', 'step') + IDENTITY]

    for x in open_:  # (time, index) of each way to close it; the earliest time wins
        # (a) counts only a parent still open when x starts: an older unclosed span already closed is no parent
        ways = ([(p['end'], p['j']) for p in spans
                 if p['i'] < x['i'] and p['j'] is not None and p['j'] > x['i'] and p['end'] > x['start']] +
                [(y['start'], y['i']) for y in spans if y['i'] > x['i'] and key(y) == key(x)] +
                [(logs[x['i']].close, len(logs))])
        t, j = min(ways)
        x['end'], x['j'], x['unclosed'] = max(t, x['start']), j, True
    return spans, stray


def owned(spans, lo, path):
    """The spans that take a transcript's time and tokens: those opened in it, plus those
    carried over by a resume (opened in a session whose window had closed by lo, still open at lo)."""
    # s['close'] is Log.close: pair()'s fallback close time, which for a main session is its
    # window end, so here `close <= lo` means the owning session's window has ended.
    return [s for s in spans if s['path'] == path or s['close'] <= lo < s['end']]


def credit(times, spans, idle, lo, hi, path=None):
    """Credit each working gap inside [lo, hi] to the open spans; return the working intervals.

    Only spans opened in this transcript take its time, plus spans carried over by
    a resume: opened in another session whose window had closed by lo, and still
    open at lo. So two main sessions that run at once do not credit each other."""
    spans = owned(spans, lo, path)
    changes = sorted([(s['start'], s['i'], 1, k) for k, s in enumerate(spans)] +
                     [(s['end'], s['j'], 0, k) for k, s in enumerate(spans)])
    stack, busy, c = [], [], 0
    for a, b in zip(times, times[1:]):
        while c < len(changes) and changes[c][0] <= a:
            _, _, push, k = changes[c]
            c += 1
            if push:
                stack.append(spans[k])
            else:
                stack.remove(spans[k])
        a2, b2 = max(a, lo), min(b, hi)
        if b - a > idle or b2 <= a2:
            continue
        busy.append((a2, b2))
        if stack:
            stack[-1]['exclusive'] += b2 - a2
            for s in stack:
                s['inclusive'] += b2 - a2
    return busy


def tokens():
    """An empty tokens record."""
    rec = dict.fromkeys(TOKEN_KINDS + ('total', 'unpriced'), 0)
    rec['cost'] = 0.0
    return rec


def add(acc, rec):
    """Add one tokens record into another (changed in place)."""
    for k, v in rec.items():
        acc[k] += v


def count(v):
    """A usage field as a token count: a positive int, else 0."""
    return v if type(v) is int and v > 0 else 0


def price_of(model):
    """(input, output, cache read) list prices for a model id, or None.

    Any prefix before 'claude-' is dropped; then the longest key that equals the id, or is
    followed by '-', '@', '[' or ':', wins (so a dated or suffixed id still matches). A '-'
    and a 1-2 digit version part is a model not in the table (claude-opus-5-7 is not claude-opus-5)."""
    if not isinstance(model, str):
        return None
    model = model[model.find('claude-'):] if 'claude-' in model else model
    keys = [k for k in PRICES if model == k or (model.startswith(k) and model[len(k)] in '-@[:' and
                                                not VERSION.match(model, len(k)))]
    return PRICES[max(keys, key=len)] if keys else None


def call_tokens(call):
    """The tokens record of one model call."""
    u, rec = call.usage, tokens()
    split = u.get('cache_creation')
    if isinstance(split, dict) and ('ephemeral_5m_input_tokens' in split or 'ephemeral_1h_input_tokens' in split):
        rec['cache_write_5m'] = count(split.get('ephemeral_5m_input_tokens'))
        rec['cache_write_1h'] = count(split.get('ephemeral_1h_input_tokens'))
    else:
        rec['cache_write_5m'] = count(u.get('cache_creation_input_tokens'))
    rec['input'], rec['cache_read'] = count(u.get('input_tokens')), count(u.get('cache_read_input_tokens'))
    rec['output'] = count(u.get('output_tokens'))
    rec['total'] = sum(rec[k] for k in TOKEN_KINDS)
    price = price_of(call.model)
    if price is None:
        rec['unpriced'] = rec['total']
        return rec
    inp, out, read_ = price
    cost = (rec['input'] * inp + rec['cache_write_5m'] * inp * 1.25 + rec['cache_write_1h'] * inp * 2 +
            rec['cache_read'] * read_ + rec['output'] * out) / 1e6
    rec['cost'] = cost * 2 if u.get('speed') == 'fast' else cost
    return rec


def kiro_value(call):
    """The tokens record of one Kiro call: its credits in `cost`, no token counts."""
    rec = tokens()
    rec['cost'] = call.usage
    return rec


def charge(calls, spans, lo, hi, path=None, value=call_tokens):
    """Charge each model call inside [lo, hi] to the open spans; return (no-span tokens, all tokens).

    value turns a call into its tokens record (kiro_value for Kiro credits).

    Uses the spans credit() uses. A span is open at time t when start <= t < end; the innermost
    is the one with the latest (start, i), the top of credit()'s stack. It gets the call in
    tok_ex; every open span gets it in tok_in. A call counts even in an idle gap. A call's time
    is its first record's, so the call that writes a start line goes to the new span, and the
    call that writes an end line goes to the outer one."""
    spans = owned(spans, lo, path)
    none, total = tokens(), tokens()
    for c in calls:
        if not lo <= c.time <= hi:
            continue
        rec = value(c)
        add(total, rec)
        open_ = [s for s in spans if s['start'] <= c.time < s['end']]
        if not open_:
            add(none, rec)
            continue
        add(max(open_, key=lambda s: (s['start'], s['i']))['tok_ex'], rec)
        for s in open_:
            add(s['tok_in'], rec)
    return none, total


def role_of(spans, main, logs=()):
    """A stream's role: from its first span's step, else from its first role line (start or end) in logs."""
    if main:
        return 'sergeant'
    if not spans:
        return 'other'
    role = (ROLES.get(spans[0]['fields'].get('step')) or
            next((ROLES[e.fields['step']] for e in logs if e.fields.get('step') in ROLES), None))
    if role:
        return role
    if all(s['fields']['skill'] == 'coupling-cohesion-review' for s in spans):
        return 'structure reviewer'
    return 'other'


def union(intervals, lo, hi):
    """Total length of the union of intervals, clipped to [lo, hi]."""
    total, end = 0.0, lo
    for a, b in sorted(intervals):
        a, b = max(a, end), min(b, hi)
        if b > a:
            total += b - a
            end = b
    return total


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def tally(spans, main, role, projects, skills, rounds, gates, all_spans):
    """Add one stream's spans to the report tables (changed in place)."""
    for s in spans:
        f = s['fields']
        step = f.get('step', '-')
        row = skills.setdefault((f['skill'], step), {'skill': f['skill'], 'step': step, 'exclusive': 0.0,
                                                     'spans': 0, 'unclosed': 0, 'tokens': tokens()})
        row['exclusive'] += s['exclusive']
        row['spans'] += 1
        row['unclosed'] += s['unclosed']
        add(row['tokens'], s['tok_ex'])
        if step in ROUND_STEPS:
            key = (f.get('task', '-'), f.get('round', '-'), step)
            row = rounds.setdefault(key, {'task': key[0], 'round': key[1], 'step': step, 'inclusive': 0.0,
                                          'spans': 0, 'unclosed': 0, 'tokens': tokens()})
            row['inclusive'] += s['inclusive']
            row['spans'] += 1
            row['unclosed'] += s['unclosed']
            add(row['tokens'], s['tok_in'])
        if main and step.startswith('gate-'):
            gates.append({'gate': step, 'feature': f.get('feature', '-'), 'sent': iso(s['start']),
                          'answered': None if s['unclosed'] else iso(s['end']),
                          'wait': s['end'] - s['start'], 'unclosed': s['unclosed']})
        all_spans.append({'transcript': os.path.relpath(s['path'], projects), 'role': role, 'skill': f['skill'],
                          'step': f.get('step'), 'task': f.get('task'), 'round': f.get('round'),
                          'feature': f.get('feature'),
                          'extra': {k: v for k, v in f.items() if k not in KNOWN},
                          'start': iso(s['start']), 'end': iso(s['end']), 'exclusive': s['exclusive'],
                          'inclusive': s['inclusive'], 'unclosed': s['unclosed'], 'tokens': s['tok_ex'],
                          'tokens_inclusive': s['tok_in']})


def main_paths(projects):
    """The main transcripts in a folder, and whether they are Kiro's: ([paths], kiro).

    Claude Code's *.jsonl when there are any; else Kiro's sess_*/messages.jsonl, in the
    folder or one folder down (so ~/.kiro/sessions/ or one <hash>/ folder)."""
    paths = sorted(glob.glob(os.path.join(projects, '*.jsonl')))
    if paths:
        return paths, False
    paths = sorted(glob.glob(os.path.join(projects, 'sess_*', 'messages.jsonl')) +
                   glob.glob(os.path.join(projects, '*', 'sess_*', 'messages.jsonl')))
    return paths, bool(paths)


def sub_paths(session):
    """The subagent transcripts of a main session: Kiro's sub-executions/*.jsonl, or Claude Code's
    <session>/subagents/agent-*.jsonl."""
    if os.path.basename(session) == 'messages.jsonl':
        return sorted(glob.glob(os.path.join(os.path.dirname(session), 'sub-executions', '*.jsonl')))
    return sorted(glob.glob(os.path.join(session[:-len('.jsonl')], 'subagents', 'agent-*.jsonl')))


def subagents(session, lo, hi):
    """The subagent streams of one main session with any event in its window [lo, hi].

    Returns ([(False, [(path, times, lo, hi, calls)], logs)], skipped counts of those kept).
    The cheap filters run first: mtime, then the first event, then the full read."""
    found, skipped = [], {}
    for sub in sub_paths(session):
        if os.path.getmtime(sub) < lo - 3600:  # last written well before the window (1 h for clock skew)
            continue
        t = first_time(sub)
        if t is None or t > hi:
            continue
        calls = []
        times, logs, sk = read(sub, calls=calls)
        if not any(lo <= t <= hi for t in times):
            continue
        for key, n in sk.items():
            bump(skipped, key, n)
        # A span opened before the window and never ended closes at the last event before
        # the window, so it cannot wrap the pass the subagent was resumed for.
        before = max((t for t in times if t < lo), default=lo)
        found.append((False, [(sub, times, lo, hi, calls)],
                      [Log(t, f, before if t < lo else times[-1], sub) for t, f in logs]))
    return found, skipped


def kiro_calls(session, calls, found, lo, hi):
    """Add one Kiro session's credits as calls: main rises to the session's calls, delegated rises to
    the calls of the subagent in found with the nearest record, each at the time of its own record.

    Returns (credits with no subagent, auxiliary credits, both in [lo, hi]; the session's check).
    Only rises within SNAP of the window are matched, since a snap moves a call by at most SNAP."""
    main_calls, delegated, auxiliary, check = kiro_credits(session)
    near = [(t, c) for t, c in delegated if lo - SNAP <= t <= hi + SNAP]
    calls.extend(at_record([c for c in main_calls if lo - SNAP <= c.time <= hi + SNAP], assistant_times(session)))
    sub_times = {parts[0][0]: assistant_times(parts[0][0]) for _, parts, _ in found}
    given, none = assign(near, sub_times)
    for _, parts, _ in found:
        parts[0][4].extend(at_record(given[parts[0][0]], sub_times[parts[0][0]]))
    return (sum(c.usage for c in none if lo <= c.time <= hi), sum(c for t, c in auxiliary if lo <= t <= hi), check)


def role_row(role):
    """An empty row of the Per role table."""
    return {'role': role, 'agents': 0, 'working': 0.0, 'tokens': tokens()}


def no_span_row(skill, step, rec):
    """A skills row with no span and no time, such as "(no span)" or "(auxiliary)"."""
    return {'skill': skill, 'step': step, 'exclusive': 0.0, 'spans': 0, 'unclosed': 0, 'tokens': rec}


def session_id(path):
    """The id of a main transcript: Claude Code's file name, or Kiro's folder name."""
    if os.path.basename(path) == 'messages.jsonl':
        return os.path.basename(os.path.dirname(path))
    return os.path.basename(path)[:-len('.jsonl')]


def last_event(times, logs, feature, lo):
    """The last of a session's event times from lo on, before another feature starts in it. logs: its log lines after lo."""
    stop = next((t for t, f in logs if f['event'] == 'start' and f.get('feature', feature) != feature), float('inf'))
    return max((t for t in times if lo <= t < stop), default=lo)


def find_windows(paths, feature, now, sessions):
    """The window of each main session of the feature, and the time of the feature's last line:
    ({path: (start, end)}, last line). A session in sessions counts without a line of its own."""
    windows, last = {}, None
    logs = {p: read(p, marked_only=True)[1] for p in paths}
    for p in paths:
        mine = [i for i, (_, f) in enumerate(logs[p]) if f.get('feature') == feature]
        if mine:
            ts = [logs[p][i][0] for i in mine]
            lo, hi = min(ts), max(ts)
            last = max(hi, last or hi)
            windows[p] = (lo, last_event(read(p)[0], logs[p][mine[-1] + 1:], feature, hi) if now else hi)
    begin = min((lo for lo, _ in windows.values()), default=float('-inf'))
    for sid in sessions:
        p = next((p for p in paths if session_id(p) == sid), None)
        if p is None:
            raise LookupError(f'no such session: {sid}')
        if p in windows:
            continue
        times = read(p)[0]
        lo = min((t for t in times if t >= begin), default=None)
        if lo is None:
            raise LookupError(f'session {sid} has no event after the first line of feature {feature}')
        windows[p] = (lo, last_event(times, [(t, f) for t, f in logs[p] if t >= lo], feature, lo))
    return windows, last


def build(projects, feature, idle, now=False, sessions=()):
    """Collect the feature's transcripts and total its time. None when no line has the feature."""
    paths, kiro = main_paths(projects)
    windows, last = find_windows(paths, feature, now, sessions)
    if not windows:
        return None
    w0, w1 = min(lo for lo, _ in windows.values()), max(hi for _, hi in windows.values())
    skills, roles, rounds, gates, skipped, all_spans, busy = {}, {}, {}, [], {}, [], []

    def merge(sk):
        for key, n in sk.items():
            bump(skipped, key, n)

    # Each group pairs its log lines as one stream: all main sessions together (so a gate
    # sent in one session and answered after a resume in another still pairs), then each
    # subagent alone. Busy time stays per transcript and is clipped to its session's window.
    # A main session's log lines outside its window are dropped. A subagent counts when any
    # of its events is in the window, so one resumed into the window (SendMessage) counts;
    # its full log pairs, and only its spans that overlap the window are reported.
    mains, stream = [], []
    subs = []
    value, checks, aux, unassigned = (kiro_value if kiro else call_tokens), [], 0.0, 0.0  # the last three: Kiro
    for p, (lo, hi) in windows.items():
        calls = []
        times, logs, sk = read(p, calls=calls)
        merge(sk)
        mains.append((p, times, lo, hi, calls))
        stream += [Log(t, f, hi, p) for t, f in logs if lo <= t <= hi]
        found, sk = subagents(p, lo, hi)
        if kiro:  # credits as calls, to the sergeant and to the subagents
            left, extra, (turn_sum, running) = kiro_calls(p, calls, found, lo, hi)
            unassigned += left
            aux += extra
            checks.append({'session': os.path.relpath(p, projects), 'turn_sum': turn_sum, 'running_total': running})
        subs += found
        merge(sk)
    stream.sort(key=lambda e: e.time)
    agent_time, unspanned = 0.0, {}  # unspanned: role -> tokens of its calls with no open span
    for main, parts, logs in [(True, mains, stream)] + subs:
        lo, hi = (w0, w1) if main else parts[0][2:4]
        spans, stray = pair(logs, lo, hi)
        if stray:
            bump(skipped, 'stray end', stray)
        if not main:
            inside = [s for s in spans if s['end'] > lo and s['start'] < hi]
            first = inside or spans  # with no line in the window, the lines from the first span's start on
            near = ([e for e in logs if lo <= e.time <= hi] or
                    [e for e in logs if first and e.time >= first[0]['start']])
            role, spans = role_of(first, main, near), inside
        else:
            role = role_of(spans, main)
        r = roles.setdefault(role, role_row(role))
        for path, times, lo, hi, calls in parts:
            mine = credit(times, spans, idle, lo, hi, path)
            busy.extend(mine)
            worked = sum(b - a for a, b in mine)
            agent_time += worked
            r['agents'] += 1
            r['working'] += worked
            none, used = charge(calls, spans, lo, hi, path, value)
            add(r['tokens'], used)
            add(unspanned.setdefault(role, tokens()), none)
        tally(spans, main, role, projects, skills, rounds, gates, all_spans)
    if unassigned:  # Kiro subagent credits with no subagent: "(no span)" of role other
        rec = kiro_value(Call(None, None, unassigned))
        add(roles.setdefault('other', role_row('other'))['tokens'], rec)
        add(unspanned.setdefault('other', tokens()), rec)
    working = union(busy, w0, w1)
    total = tokens()
    for r in roles.values():
        add(total, r['tokens'])
    # One "(no span)" row per role, after the timed rows so their order does not change.
    size = 'cost' if kiro else 'total'  # Kiro records hold credits in cost and no token counts
    no_span = [no_span_row('(no span)', role, t)
               for role, t in sorted(unspanned.items(), key=lambda x: (-x[1][size], x[0])) if t[size]]
    if aux:  # Kiro auxiliary credits: in the total and their own row, in no role
        rec = kiro_value(Call(None, None, aux))
        add(total, rec)
        no_span.append(no_span_row('(auxiliary)', '-', rec))
    kiro_keys = {'kiro': True, 'credit_check': checks} if kiro else {}
    return {
        'feature': feature, 'window': {'start': iso(w0), 'end': iso(w1)}, 'idle_minutes': idle / 60,
        'last_line': iso(last) if last else None, 'after_last_line': w1 - last if last else w1 - w0,
        'transcripts': {'sessions': len(mains), 'subagents': len(subs)},
        'totals': {'elapsed': w1 - w0, 'working': working, 'idle': w1 - w0 - working, 'agent_time': agent_time},
        'tokens': total,
        'skills': sorted(skills.values(), key=lambda r: (-r['exclusive'], r['skill'], r['step'])) + no_span,
        'roles': sorted(roles.values(), key=lambda r: (-r['working'], r['role'])),
        'rounds': [rounds[k] for k in sorted(rounds, key=lambda k: (k[0], len(k[1]), k[1], k[2]))],
        'gates': sorted(gates, key=lambda g: g['sent']),
        'skipped': skipped,
        'spans': all_spans,
        **kiro_keys,
    }


def mins(s):
    return f'{s / 60:.1f} min'


def toks(rec):
    """'Tokens | Est. cost' cells: tokens as millions from 100,000 up; no cost when all are unpriced,
    and a trailing '*' when only part of them are."""
    n, unpriced = rec['total'], rec['unpriced']
    cost = '-' if n and unpriced == n else f"${rec['cost']:.2f}" + ('*' if unpriced else '')
    return f"{n / 1e6:.1f}M | {cost}" if n >= 100000 else f'{n} | {cost}'


def pct(part, whole):
    """A share as a whole percent; '<1%' for a share above 0 and under 1%, '-' when there is no whole."""
    if not whole:
        return '-'
    share = 100 * part / whole
    return '<1%' if 0 < share < 1 else f'{share:.0f}%'


def credits_note(r):
    """The Kiro note under the totals: where credits come from, and each session's check when it differs."""
    note = ("Credits come from Kiro's running credit totals, one rise per model call. "
            "A subagent's credits go to the subagent with the nearest record.")
    for c in r['credit_check']:
        if c['running_total'] is None:
            note += f" No credit data was found in {c['session']}."
        elif abs(c['turn_sum'] - c['running_total']) > 0.01:
            note += (f" Check for {c['session']}: its turns add up to {c['turn_sum']:.2f} credits, "
                     f"its running totals to {c['running_total']:.2f}.")
    return note


def as_credits(r):
    """The Kiro JSON: each tokens record becomes `credits`, its cost rounded to 6 places
    (in spans, `tokens_inclusive` becomes `credits_inclusive`)."""
    def swap(d):
        return {k.replace('tokens', 'credits'): round(v['cost'], 6) if k.startswith('tokens') else v
                for k, v in d.items()}
    out = swap(r)
    for key in ('skills', 'roles', 'rounds', 'spans'):
        out[key] = [swap(x) for x in r[key]]
    return out


def usage(r):
    """The one line for a message: tokens and estimated cost (or Kiro credits), and working time."""
    rec, work = r['tokens'], r['totals']['working']
    if r.get('kiro'):
        spent = f"{rec['cost']:.1f} credits" if rec['cost'] else 'no credit data'
    elif not rec['total']:
        spent = 'no token data'
    else:
        n, cost = rec['total'], rec['cost']
        spent = f'{n / 1e6:.1f}M tokens' if n >= 100000 else f'{n} tokens'
        if rec['unpriced'] == n:
            spent += ' (no price known)'
        else:
            spent += f", about ${cost:.{0 if cost >= 10 else 2}f}" + (' plus tokens with no known price' if rec['unpriced'] else '')
    return f"Usage: {spent}, {f'{work / 3600:.1f} hours' if work >= 5400 else f'{work / 60:.0f} minutes'} of work"


def markdown(r):
    t = r['totals']
    kiro = r.get('kiro')
    # Kiro shows one Credits column where Claude Code shows Tokens and Est. cost.
    cols, dash = ('Credits', '---|') if kiro else ('Tokens | Est. cost', '---|---|')
    cells = (lambda rec: f"{rec['cost']:.2f}") if kiro else toks
    note = 'Est. cost uses list prices built into the script; the real bill depends on the platform and plan.'
    if kiro:
        note = credits_note(r)
    elif r['tokens']['unpriced']:
        note += (f" {r['tokens']['unpriced']} tokens are from models with no price and have no cost"
                 " (* part of the row's tokens have no price).")
    if r['after_last_line'] > r['idle_minutes'] * 60:
        note += (f" The feature's last log line is at {r['last_line']}: later work is in the totals, but its steps may be"
                 " missing." if r['last_line'] else ' No log line has the feature, so its steps are missing.')
    out = [f"# Time report: feature `{r['feature']}`", '', usage(r), '',
           f"Window {r['window']['start']} to {r['window']['end']}. Transcripts: {r['transcripts']['sessions']} "
           f"main sessions, {r['transcripts']['subagents']} subagents. Idle cut-off: {r['idle_minutes']:g} min.", '',
           '## Totals', '', f'| Elapsed | Working | Idle | Agent hours | {cols} |', '|---|---|---|---|' + dash,
           f"| {mins(t['elapsed'])} | {mins(t['working'])} | {mins(t['idle'])} | {t['agent_time'] / 3600:.2f} h | "
           f"{cells(r['tokens'])} |", '', note,
           '', '## Per skill and step (exclusive)', '', f'| Skill | Step | Time | Spans | Unclosed | {cols} |',
           '|---|---|---|---|---|' + dash]
    out += [f"| {x['skill']} | {x['step']} | "
            f"{'-' if x['skill'] in ('(no span)', '(auxiliary)') else mins(x['exclusive'])} | "
            f"{x['spans']} | {x['unclosed']} | {cells(x['tokens'])} |" for x in r['skills']]
    # Shares are of the role rows, so each column adds up to 100% (Kiro auxiliary credits are in no role).
    spent = '% credits' if kiro else '% cost'
    work_sum, cost_sum = sum(x['working'] for x in r['roles']), sum(x['tokens']['cost'] for x in r['roles'])
    out += ['', '## Per role', '', f'| Role | Agents | Working | % time | {cols} | {spent} |',
            '|---|---|---|---|' + dash + '---|']
    out += [f"| {x['role']} | {x['agents']} | {mins(x['working'])} | {pct(x['working'], work_sum)} | "
            f"{cells(x['tokens'])} | {pct(x['tokens']['cost'], cost_sum)} |" for x in r['roles']]
    out += ['', '## Per task and round (inclusive)', '',
            f'| Task | Round | Step | Time | Spans | Unclosed | {cols} |', '|---|---|---|---|---|---|' + dash]
    out += [f"| {x['task']} | {x['round']} | {x['step']} | {mins(x['inclusive'])} | {x['spans']} | {x['unclosed']} | "
            f"{cells(x['tokens'])} |" for x in r['rounds']]
    out += ['', '## Gate waits', '', '| Gate | Feature | Sent | Answered | Wait | Unclosed |',
            '|---|---|---|---|---|---|']
    out += [f"| {g['gate']} | {g['feature']} | {g['sent']} | {g['answered'] or '-'} | {mins(g['wait'])} | "
            f"{'yes' if g['unclosed'] else 'no'} |" for g in r['gates']]
    out += ['', '## Skipped lines', '']
    out += [f'- {k}: {n}' for k, n in sorted(r['skipped'].items())] or ['None.']
    return '\n'.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('projects_dir')
    ap.add_argument('--feature', required=True, help='The feature= value the sergeant logs.')
    ap.add_argument('--now', action='store_true', help="Count on after the feature's last log line, up to now.")
    ap.add_argument('--session', action='append', default=[], metavar='ID',
                    help='Also count this main session, which has no line of the feature. Repeatable.')
    ap.add_argument('--idle', type=float, default=5, help='Longest pause, in minutes, that counts as work (default 5).')
    ap.add_argument('--json', action='store_true', help='Print the report as JSON instead of markdown.')
    a = ap.parse_args(argv)
    if not os.path.isdir(a.projects_dir):
        print(f'no such folder: {a.projects_dir}', file=sys.stderr)
        return 2
    try:
        r = build(a.projects_dir, a.feature, a.idle * 60, a.now, a.session)
    except LookupError as e:
        print(e, file=sys.stderr)
        return 2
    if r is None:
        print(f'no log lines for feature {a.feature}', file=sys.stderr)
        return 1
    print(json.dumps(as_credits(r) if r.get('kiro') else r, indent=2) if a.json else markdown(r))
    return 0


if __name__ == '__main__':
    sys.exit(main())
