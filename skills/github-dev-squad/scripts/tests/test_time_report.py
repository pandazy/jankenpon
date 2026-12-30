"""Tests for time-report.py. Run: python3 -I -m unittest discover -s <scripts>/tests -t <scripts>/tests"""
import json
import os
import unittest
from datetime import datetime, timedelta, timezone

from helpers import TempTree, load, run

S = load('time-report')
BASE = datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc)
INF = float('inf')


def ts(m):
    return (BASE + timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M:%S.000Z')


def L(skill, event, **kw):
    return ' '.join([f'[skill-log] skill={skill} event={event}'] + [f'{k}={v}' for k, v in kw.items()])


def say(m, *lines):
    return {'type': 'assistant', 'timestamp': ts(m),
            'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': '\n'.join(lines)}]}}


def ev(m):
    return {'type': 'user', 'timestamp': ts(m), 'message': {'role': 'user', 'content': 'ok'}}


def jsonl(*recs):
    return ''.join((r if isinstance(r, str) else json.dumps(r)) + '\n' for r in recs)


def F(skill, event, **kw):
    return dict(skill=skill, event=event, **kw)


def spans(times, logs, idle=300):
    sp, stray = S.pair([(t, f, times[-1]) for t, f in logs])
    S.credit(times, sp, idle, -INF, INF)
    return sp, stray


class Parse(unittest.TestCase):
    def test_grammar_and_optional_fields(self):
        found, bad = S.log_lines('  [skill-log] skill=squad event=start step=audit task=A1 round=2 '
                                 'feature=f x=y  ')
        self.assertEqual(bad, 0)
        self.assertEqual(found, [{'skill': 'squad', 'event': 'start', 'step': 'audit', 'task': 'A1',
                                  'round': '2', 'feature': 'f', 'x': 'y'}])

    def test_line_must_stand_alone(self):
        self.assertEqual(S.log_lines('I wrote [skill-log] skill=a event=start today'), ([], 0))

    def test_fenced_block_does_not_count(self):
        text = 'intro\n```\n[skill-log] skill=a event=start\n```\n~~~\n[skill-log] skill=c event=start\n~~~\n' \
               '[skill-log] skill=b event=end'
        self.assertEqual(S.log_lines(text), ([{'skill': 'b', 'event': 'end'}], 0))

    def test_backticks_around_the_line_are_stripped(self):
        self.assertEqual(S.log_lines(' `[skill-log] skill=a event=start` '), ([{'skill': 'a', 'event': 'start'}], 0))

    def test_list_marker_is_stripped(self):
        text = '- [skill-log] skill=a event=start\n* [skill-log] skill=b event=end\n- `[skill-log] skill=c event=end`'
        self.assertEqual([f['skill'] for f in S.log_lines(text)[0]], ['a', 'b', 'c'])

    def test_stripping_does_not_admit_mid_sentence_or_fenced_lines(self):
        text = ('- I wrote `[skill-log] skill=a event=start` here\n`[skill-log] skill=a event=start` was it\n'
                '```\n- [skill-log] skill=a event=start\n`[skill-log] skill=a event=start`\n```')
        self.assertEqual(S.log_lines(text), ([], 0))

    def test_malformed_log_lines_are_counted(self):
        text = '[skill-log] skill=a event=begin\n[skill-log] event=start\n[skill-log] skill=a event=start oops\n' \
               '[skill-log]'
        self.assertEqual(S.log_lines(text), ([], 4))

    def test_one_line_code_does_not_open_a_fence(self):
        text = '```text```\n[skill-log] skill=a event=start\n```python\n[skill-log] skill=b event=start\n```'
        self.assertEqual(S.log_lines(text), ([{'skill': 'a', 'event': 'start'}], 0))

    def test_fence_closes_only_on_the_same_kind(self):
        text = ('```\n~~~\n[skill-log] skill=a event=start\n```\n'
                '````\n```\n[skill-log] skill=b event=start\n`````\n'
                '~~~\n``` x\n~~~\n[skill-log] skill=c event=start')
        self.assertEqual(S.log_lines(text), ([{'skill': 'c', 'event': 'start'}], 0))

    def test_format_example_values_are_bad_lines(self):
        text = ('- [skill-log] skill=squad event=start step=phase-<n> feature=<f>\n'
                '[skill-log] skill=x event=<start|end>\n[skill-log] skill=a|b event=end')
        self.assertEqual(S.log_lines(text), ([], 3))

    def test_crlf_line_endings(self):
        text = '[skill-log] skill=a event=start\r\n[skill-log] skill=b event=end step=s\r\n'
        self.assertEqual(S.log_lines(text), ([{'skill': 'a', 'event': 'start'},
                                              {'skill': 'b', 'event': 'end', 'step': 's'}], 0))

    def test_value_may_hold_equals_sign(self):
        self.assertEqual(S.log_lines('[skill-log] skill=a event=start step=x=y')[0], [F('a', 'start', step='x=y')])

    def test_duplicate_key_keeps_the_last_value(self):
        self.assertEqual(S.log_lines('[skill-log] skill=a event=start event=end')[0], [F('a', 'end')])

    def test_two_log_lines_run_together_are_one_bad_line(self):
        self.assertEqual(S.log_lines('[skill-log] skill=a event=start [skill-log] skill=a event=end'), ([], 1))

    def test_other_markers_are_not_stripped(self):
        text = '> [skill-log] skill=a event=start\n**[skill-log] skill=a event=start**\n1. [skill-log] skill=a event=start'
        self.assertEqual(S.log_lines(text), ([], 0))


class Read(TempTree):
    def test_only_assistant_text_counts_and_bad_lines_are_skipped(self):
        log = L('x', 'start')
        body = jsonl(
            'not json',
            {'type': 'user', 'message': {'content': 'no time'}},
            '[1]',
            '',
            {'type': 'user', 'timestamp': ts(0), 'message': {'content': log}},
            {'type': 'assistant', 'timestamp': ts(1),
             'message': {'content': [{'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': {'command': log}}]}},
            {'type': 'user', 'timestamp': ts(2),
             'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'content': log}]}},
            {'type': 'assistant', 'timestamp': ts(3), 'message': {'content': log}},
            {'type': 'assistant', 'timestamp': ts(4),
             'message': {'content': [{'type': 'text', 'text': log + '\n[skill-log] skill=x'}, 'junk']}},
            {'type': 'assistant', 'timestamp': ts(5), 'message': {'content': {'type': 'text', 'text': log}}},
            {'type': 'assistant', 'timestamp': ts(6), 'message': 'odd'},
            {'type': 'assistant', 'timestamp': 'yesterday', 'message': {'content': log}},
            {'type': 'file-history-snapshot'},
            {'type': 'summary', 'summary': 'no time'},
        )
        times, logs, skipped = S.read(self.write({'a.jsonl': body}) + '/a.jsonl')
        self.assertEqual(len(times), 7)
        self.assertEqual([t for t, _ in logs], [times[3], times[4]])
        # only user and assistant records count as "no timestamp"; '[1]' and the other types do not
        self.assertEqual(skipped, {'bad json': 1, 'no timestamp': 2, 'bad log line': 1})

    def test_thinking_parts_do_not_count(self):
        rec = {'type': 'assistant', 'timestamp': ts(0), 'message': {'content': [
            {'type': 'thinking', 'thinking': L('a', 'start'), 'signature': 's'},
            {'type': 'redacted_thinking', 'data': L('a', 'start')},
            {'type': 'image', 'source': {'data': L('a', 'start')}},
            {'type': 'text', 'text': L('b', 'start')}]}}
        self.assertEqual(S.texts(rec), [L('b', 'start')])
        times, logs, _ = S.read(self.write({'a.jsonl': jsonl(rec)}) + '/a.jsonl')
        self.assertEqual([f['skill'] for _, f in logs], ['b'])

    def test_first_time(self):
        self.write({'a.jsonl': jsonl('junk', {'type': 'x'}, ev(7), ev(8)), 'b.jsonl': jsonl('junk')})
        self.assertEqual(S.first_time(self.path('a.jsonl')), S.stamp(ev(7)))
        self.assertIsNone(S.first_time(self.path('b.jsonl')))


class Spans(unittest.TestCase):
    def test_nesting_credits_innermost_and_totals_inclusive(self):
        times = [0, 60, 120, 180, 240]
        logs = [(0, F('squad', 'start', step='audit')), (60, F('logic-gap-review', 'start')),
                (180, F('logic-gap-review', 'end')), (240, F('squad', 'end', step='audit'))]
        (audit, lgr), stray = spans(times, logs)
        self.assertEqual((audit['exclusive'], audit['inclusive'], lgr['exclusive']), (120, 240, 120))
        self.assertEqual((audit['unclosed'], lgr['unclosed'], stray), (False, False, 0))

    def test_end_closes_newest_span_with_same_skill_and_step(self):
        times = [0, 60, 120, 180]
        logs = [(0, F('a', 'start', step='s', task='A1')), (60, F('a', 'start', step='t')),
                (60, F('a', 'start', step='s', task='A2')), (120, F('a', 'end', step='s'))]
        outer, mid, inner = spans(times, logs)[0]
        self.assertEqual((inner['end'], inner['unclosed']), (120, False))
        self.assertEqual((outer['end'], outer['unclosed']), (180, True))  # other task: not closed by the start
        self.assertEqual((mid['end'], mid['unclosed']), (180, True))

    def test_end_matches_identity_fields_both_lines_carry(self):
        times = [0, 60, 120, 180, 240]
        logs = [(0, F('d', 'start', step='phase-4', feature='f')), (60, F('d', 'start', step='phase-4', feature='g')),
                (120, F('d', 'end', step='phase-4', feature='f')), (180, F('d', 'end', step='phase-4', feature='g'))]
        f, g = spans(times, logs)[0]
        self.assertEqual((f['end'], f['unclosed'], g['end'], g['unclosed']), (120, False, 180, False))
        # an end with another round is stray; an end that omits a field still matches
        logs = [(0, F('d', 'start', step='develop', task='A1', round='1')),
                (60, F('d', 'end', step='develop', task='A1', round='2')), (120, F('d', 'end', step='develop'))]
        (dev,), stray = spans(times, logs)
        self.assertEqual((dev['end'], dev['unclosed'], stray), (120, False, 1))

    def test_unclosed_closes_at_end_of_a_span_opened_before_it(self):
        times = [0, 60, 120, 180, 240]
        logs = [(0, F('d', 'start', step='audit')), (60, F('d', 'start', step='dry')),
                (180, F('d', 'end', step='audit'))]
        audit, dry = spans(times, logs)[0]
        self.assertEqual((dry['end'], dry['unclosed'], dry['exclusive']), (180, True, 120))
        self.assertEqual((audit['end'], audit['unclosed'], audit['inclusive']), (180, False, 180))

    def test_unclosed_closes_at_next_start_with_same_identity(self):
        times = [0, 60, 120, 180, 240]
        logs = [(0, F('d', 'start', step='dry', task='A1')), (60, F('d', 'start', step='req')),
                (60, F('d', 'end', step='req')), (120, F('d', 'start', step='dry', task='A1'))]
        first, req, second = spans(times, logs)[0]
        self.assertEqual((first['end'], first['unclosed'], first['exclusive']), (120, True, 120))
        self.assertEqual((req['end'], req['unclosed']), (60, False))
        self.assertEqual((second['end'], second['unclosed']), (240, True))

    def test_unclosed_child_closes_with_its_unclosed_parent(self):
        times = [0, 60, 120, 180, 240]
        logs = [(0, F('d', 'start', step='dry')), (60, F('d', 'start', step='req')),
                (120, F('d', 'start', step='dry'))]
        dry1, req, dry2 = spans(times, logs)[0]
        self.assertEqual((dry1['end'], req['end'], dry2['end']), (120, 120, 240))
        self.assertTrue(dry1['unclosed'] and req['unclosed'] and dry2['unclosed'])

    def test_unclosed_outer_span_closes_at_last_event(self):
        times = [0, 60, 120, 180, 240, 300]
        logs = [(0, F('d', 'start', step='develop', task='A1', round='1')), (60, F('d', 'start', step='read')),
                (120, F('d', 'end', step='read'))]
        dev, read = spans(times, logs)[0]
        self.assertEqual((dev['end'], dev['unclosed'], dev['inclusive'], dev['exclusive']), (300, True, 300, 240))
        self.assertEqual((read['end'], read['unclosed']), (120, False))

    def test_stray_end(self):
        sp, stray = spans([0, 60], [(0, F('a', 'end', step='x')), (60, F('a', 'end'))])
        self.assertEqual((sp, stray), ([], 2))

    def test_idle_gap_and_long_tool_call_drop_out(self):
        # events at 0, 1 and 10 min: the 9-minute gap (a long tool call) is not work at --idle 5
        times = [0, 60, 600]
        logs = [(0, F('a', 'start')), (600, F('a', 'end'))]
        self.assertEqual(spans(times, logs)[0][0]['exclusive'], 60)
        self.assertEqual(spans(times, logs, idle=600)[0][0]['exclusive'], 600)

    def test_roles(self):
        def sp(*fs):
            return [{'fields': f} for f in fs]
        self.assertEqual(S.role_of([], True), 'sergeant')
        self.assertEqual(S.role_of([], False), 'other')
        self.assertEqual(S.role_of(sp(F('d', 'start', step='develop'), F('d', 'start', step='read')), False),
                         'developer')
        self.assertEqual(S.role_of(sp(F('d', 'start', step='audit')), False), 'auditor')
        self.assertEqual(S.role_of(sp(F('d', 'start', step='structure-audit')), False), 'structure auditor')
        self.assertEqual(S.role_of(sp(F('coupling-cohesion-review', 'start')), False), 'structure reviewer')
        self.assertEqual(S.role_of(sp(F('coupling-cohesion-review', 'start'), F('x', 'start')), False), 'other')


def feature_tree():
    """Two sessions of feature f (s1 window 0..30, s2 window 100..105 min) with subagents in and out."""
    ds = 'squad'
    return {
        's1.jsonl': jsonl(
            ev(-10), say(0, L(ds, 'start', step='phase-1', feature='f')), ev(1), ev(2),
            say(3, L(ds, 'end', step='phase-1', feature='f'), L(ds, 'start', step='gate-G1', feature='f')),
            ev(4), say(30, L(ds, 'end', step='gate-G1', feature='f')), ev(40),
            ev(149), say(150, L(ds, 'start', step='phase-1', feature='g'))),
        's1/subagents/agent-dev.jsonl': jsonl(
            say(5, L(ds, 'start', step='develop', task='A1', round=1)), say(6, L(ds, 'start', step='read')), ev(7),
            say(8, L(ds, 'end', step='read')), ev(9), say(10, L(ds, 'end', step='develop', task='A1', round=1))),
        's1/subagents/agent-late.jsonl': jsonl(say(200, L(ds, 'start', step='develop')), ev(201)),
        's1/subagents/agent-early.jsonl': jsonl(say(-20, L(ds, 'start', step='develop')), ev(-19)),
        's1/subagents/agent-empty.jsonl': jsonl('junk'),
        's1/subagents/agent-gap.jsonl': jsonl(say(50, L(ds, 'start', step='develop')), ev(51)),  # between windows
        's2/subagents/agent-sa.jsonl': jsonl(
            say(101, L(ds, 'start', step='structure-audit', task='G1')), ev(102),
            say(103, L(ds, 'end', step='structure-audit', task='G1'))),
        's2.jsonl': jsonl(
            'broken', say(100, L(ds, 'start', step='phase-2', feature='f')), ev(101),
            say(101, L(ds, 'end', step='phase-9')), say(105, L(ds, 'end', step='phase-2', feature='f'))),
        's2/subagents/agent-aud.jsonl': jsonl(
            say(100, L(ds, 'start', step='audit', task='A1', round=1)), say(101, L('logic-gap-review', 'start')),
            ev(102), say(103, L('logic-gap-review', 'end')), ev(104),
            say(105, L(ds, 'end', step='audit', task='A1', round=1))),
        's2/subagents/agent-ccr.jsonl': jsonl(
            say(101, L('coupling-cohesion-review', 'start')), ev(102), say(103, L('coupling-cohesion-review', 'end'))),
        's2/subagents/agent-other.jsonl': jsonl(say(101, 'hello'), ev(102)),
        's3.jsonl': jsonl(
            say(50, '```', L(ds, 'start', step='phase-1', feature='f'), '```'),
            {'type': 'assistant', 'timestamp': ts(51), 'message': {'content': [
                {'type': 'tool_use', 'id': 't', 'name': 'Bash', 'input': {'command': L(ds, 'start', feature='f')}}]}}),
        'notes.txt': 'not a transcript',
    }


class Cli(TempTree):
    def report(self, *args):
        code, out, err = run('time-report', self.write(feature_tree()), '--feature', 'f', '--json', *args)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_window_transcripts_and_totals(self):
        r = self.report()
        self.assertEqual(r['window'], {'start': ts(0)[:19] + 'Z', 'end': ts(105)[:19] + 'Z'})
        self.assertEqual(r['transcripts'], {'sessions': 2, 'subagents': 5})
        self.assertEqual({k: v / 60 for k, v in r['totals'].items()},
                         {'elapsed': 105, 'working': 14, 'idle': 91, 'agent_time': 24})
        self.assertEqual(r['skipped'], {'bad json': 1, 'stray end': 1})

    def test_roles_rounds_gates_and_skills(self):
        r = self.report()
        self.assertEqual({x['role']: (x['agents'], x['working'] / 60) for x in r['roles']},
                         {'sergeant': (2, 9), 'developer': (1, 5), 'auditor': (1, 5), 'structure auditor': (1, 2),
                          'structure reviewer': (1, 2), 'other': (1, 1)})
        self.assertEqual([(x['task'], x['round'], x['step'], x['inclusive'] / 60) for x in r['rounds']],
                         [('A1', '1', 'audit', 5), ('A1', '1', 'develop', 5)])
        self.assertEqual([(g['gate'], g['feature'], g['sent'], g['answered'], g['wait'] / 60, g['unclosed'])
                          for g in r['gates']], [('gate-G1', 'f', ts(3)[:19] + 'Z', ts(30)[:19] + 'Z', 27, False)])
        skills = {(x['skill'], x['step']): (x['exclusive'] / 60, x['spans'], x['unclosed']) for x in r['skills']}
        self.assertEqual(skills[('squad', 'develop')], (3, 1, 0))
        self.assertEqual(skills[('squad', 'read')], (2, 1, 0))
        self.assertEqual(skills[('logic-gap-review', '-')], (2, 1, 0))
        self.assertNotIn(('squad', 'phase-9'), skills)
        self.assertEqual(r['skills'][0]['exclusive'], max(x['exclusive'] for x in r['skills']))

    def test_main_session_is_clipped_to_window(self):
        r = self.report()
        steps = [s['step'] for s in r['spans'] if s['transcript'] == 's1.jsonl']
        self.assertEqual(steps, ['phase-1', 'gate-G1'])  # the feature=g line at 150 min is outside

    def test_idle_option(self):
        r = self.report('--idle', '30')
        # s1: 0-4 and the 26-min gate wait now count (30-40 is past s1's window end); s2: 5 min
        self.assertEqual(next(x for x in r['roles'] if x['role'] == 'sergeant')['working'] / 60, 35)
        self.assertEqual(r['idle_minutes'], 30)

    def test_unknown_keys_kept_in_json(self):
        self.write({'s.jsonl': jsonl(say(0, L('a', 'start', feature='f', colour='red')), ev(1))})
        code, out, _ = run('time-report', self.root, '--feature', 'f', '--json')
        self.assertEqual(code, 0)
        span = json.loads(out)['spans'][0]
        self.assertEqual((span['extra'], span['unclosed']), ({'colour': 'red'}, True))

    def test_gap_across_the_window_edge_counts_only_inside(self):
        # events at -3, 0, 2, 4, 7 min; the window is 0..4. The 3-minute gaps that cross an edge
        # are under the cut-off, but only their parts inside the window count.
        ds = 'squad'
        self.write({'s.jsonl': jsonl(ev(-3), say(0, L(ds, 'start', step='phase-1', feature='f')), ev(2),
                                     say(4, L(ds, 'end', step='phase-1', feature='f')), ev(7))})
        code, out, _ = run('time-report', self.root, '--feature', 'f', '--json')
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)['totals']['working'], 4 * 60)

    def test_markdown(self):
        code, out, _ = run('time-report', self.write(feature_tree()), '--feature', 'f')
        self.assertEqual(code, 0)
        for want in ['# Time report: feature `f`', '| 105.0 min | 14.0 min | 91.0 min | 0.40 h |',
                     '| squad | develop | 3.0 min | 1 | 0 |', '| developer | 1 | 5.0 min |',
                     '| A1 | 1 | audit | 5.0 min | 1 | 0 |', '| Gate | Feature | Sent | Answered | Wait | Unclosed |',
                     f'| gate-G1 | f | {ts(3)[:19]}Z | {ts(30)[:19]}Z | 27.0 min | no |',
                     '- bad json: 1', '- stray end: 1', 'Idle cut-off: 5 min.']:
            self.assertIn(want, out)

    def json_of(self, files, *args):
        code, out, err = run('time-report', self.write(files), '--feature', 'f', '--json', *args)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_each_session_has_its_own_window(self):
        # s1 holds f (0..3), then g (10..20) with its own subagent; f resumes in s2 (50..53).
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-1', feature='f')), ev(1), ev(2),
                              say(3, L(ds, 'end', step='phase-1', feature='f')),
                              say(10, L(ds, 'start', step='phase-1', feature='g')), ev(11), ev(12),
                              say(20, L(ds, 'end', step='phase-1', feature='g'))),
            's1/subagents/agent-f.jsonl': jsonl(say(1, L(ds, 'start', step='develop', task='F1')), ev(2)),
            's1/subagents/agent-g.jsonl': jsonl(say(12, L(ds, 'start', step='develop', task='G1')), ev(13)),
            's2.jsonl': jsonl(say(50, L(ds, 'start', step='phase-2', feature='f')), ev(51),
                              say(53, L(ds, 'end', step='phase-2', feature='f')))})
        self.assertEqual(r['transcripts'], {'sessions': 2, 'subagents': 1})
        self.assertEqual({k: v / 60 for k, v in r['totals'].items()},
                         {'elapsed': 53, 'working': 6, 'idle': 47, 'agent_time': 7})
        self.assertEqual([(s['feature'], s['step'], s['task']) for s in r['spans']],
                         [('f', 'phase-1', None), ('f', 'phase-2', None), (None, 'develop', 'F1')])

    def test_gate_pairs_across_resumed_sessions(self):
        # sent in z.jsonl, answered after a resume in a.jsonl (file order is not time order)
        ds = 'squad'
        r = self.json_of({'z.jsonl': jsonl(say(0, L(ds, 'start', step='gate-G2', feature='f')), ev(1)),
                          'a.jsonl': jsonl(ev(29), say(30, L(ds, 'end', step='gate-G2', feature='f')))})
        self.assertEqual(r['gates'], [{'gate': 'gate-G2', 'feature': 'f', 'sent': ts(0)[:19] + 'Z',
                                       'answered': ts(30)[:19] + 'Z', 'wait': 1800.0, 'unclosed': False}])
        self.assertEqual(r['skipped'], {})
        self.assertEqual(r['spans'][0]['transcript'], 'z.jsonl')

    def test_unclosed_main_span_closes_at_window_end(self):
        ds = 'squad'
        files = {'s.jsonl': jsonl(say(0, L(ds, 'start', step='phase-1', feature='f')), ev(1),
                                  say(2, L(ds, 'start', step='gate-G3', feature='f')), ev(3), ev(4), ev(8))}
        r = self.json_of(files)
        self.assertEqual([(s['step'], s['end'], s['unclosed']) for s in r['spans']],
                         [('phase-1', ts(2)[:19] + 'Z', True), ('gate-G3', ts(2)[:19] + 'Z', True)])
        self.assertEqual((r['gates'][0]['answered'], r['gates'][0]['wait']), (None, 0))
        out = run('time-report', self.root, '--feature', 'f')[1]
        self.assertIn(f'| gate-G3 | f | {ts(2)[:19]}Z | - | 0.0 min | yes |', out)

    def test_two_live_sessions_keep_their_own_time(self):
        # s1 runs phase-4 from 0 to 10 min; s2, live at the same time, runs gate-G3 from 2 to 4.
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-4', feature='f')), *[ev(m) for m in range(1, 10)],
                              say(10, L(ds, 'end', step='phase-4', feature='f'))),
            's2.jsonl': jsonl(say(2, L(ds, 'start', step='gate-G3', feature='f')), ev(3),
                              say(4, L(ds, 'end', step='gate-G3', feature='f')))})
        got = {s['step']: (s['transcript'], s['exclusive'] / 60, s['inclusive'] / 60) for s in r['spans']}
        self.assertEqual(got, {'phase-4': ('s1.jsonl', 10, 10), 'gate-G3': ('s2.jsonl', 2, 2)})
        self.assertEqual(r['totals']['agent_time'] / 60, 12)

    def test_two_live_sessions_do_not_swap_ends(self):
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-4', feature='f')), *[ev(m) for m in range(1, 5)],
                              say(5, L(ds, 'end', step='phase-4', feature='f'))),
            's2.jsonl': jsonl(say(1, L(ds, 'start', step='phase-4', feature='f')), *[ev(m) for m in range(2, 8)],
                              say(8, L(ds, 'end', step='phase-4', feature='f')))})
        self.assertEqual([(s['transcript'], s['start'], s['end'], s['unclosed']) for s in r['spans']],
                         [('s1.jsonl', ts(0)[:19] + 'Z', ts(5)[:19] + 'Z', False),
                          ('s2.jsonl', ts(1)[:19] + 'Z', ts(8)[:19] + 'Z', False)])

    def test_resumed_session_credits_the_carried_over_phase(self):
        # phase-2 opens in s1; the gate sent in s1 is answered after a resume in s2, and phase-2 goes on there.
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-2', feature='f')), ev(1),
                              say(2, L(ds, 'start', step='gate-G2', feature='f'))),
            's2.jsonl': jsonl(ev(29), say(30, L(ds, 'end', step='gate-G2', feature='f')), ev(31), ev(32),
                              say(33, L(ds, 'end', step='phase-2', feature='f')))})
        got = {s['step']: (s['exclusive'] / 60, s['unclosed']) for s in r['spans']}
        self.assertEqual(got, {'phase-2': (5, False), 'gate-G2': (0, False)})

    def test_carry_over_runs_through_a_middle_session(self):
        # phase-4 opens in s1 and ends in s3; s2 in between answers one gate and sends the next.
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-4', feature='f')), ev(1),
                              say(2, L(ds, 'start', step='gate-G3', feature='f'))),
            's2.jsonl': jsonl(say(10, L(ds, 'end', step='gate-G3', feature='f')), ev(11),
                              say(12, L(ds, 'start', step='gate-G3', feature='f'))),
            's3.jsonl': jsonl(say(20, L(ds, 'end', step='gate-G3', feature='f')), ev(21),
                              say(22, L(ds, 'end', step='phase-4', feature='f')))})
        got = [(s['transcript'], s['step'], s['exclusive'] / 60, s['unclosed']) for s in r['spans']]
        self.assertEqual(got, [('s1.jsonl', 'phase-4', 6, False), ('s1.jsonl', 'gate-G3', 0, False),
                               ('s2.jsonl', 'gate-G3', 0, False)])
        self.assertEqual([(g['wait'] / 60, g['unclosed']) for g in r['gates']], [(8, False), (8, False)])

    def resumed_tree(self, *sub):
        """Session s (window 20..40 min) and one subagent with the given records."""
        ds = 'squad'
        return {'s.jsonl': jsonl(say(20, L(ds, 'start', step='phase-3', feature='f')), *[ev(m) for m in range(21, 40)],
                                 say(40, L(ds, 'end', step='phase-3', feature='f'))),
                's/subagents/agent-x.jsonl': jsonl(*sub)}

    def test_resumed_subagent_counts_without_its_time_before_the_window(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='develop', task='A1', round=1)), ev(1), ev(2),
            say(3, L(ds, 'end', step='develop', task='A1', round=1)),
            'bad json before the resume',
            say(25, L(ds, 'start', step='develop', task='A1', round=2)), ev(26), ev(27),
            say(28, L(ds, 'end', step='develop', task='A1', round=2))))
        self.assertEqual(r['transcripts'], {'sessions': 1, 'subagents': 1})
        self.assertEqual({x['role']: x['working'] / 60 for x in r['roles']}, {'sergeant': 20, 'developer': 3})
        self.assertEqual([(x['round'], x['inclusive'] / 60, x['unclosed']) for x in r['rounds']], [('2', 3, 0)])
        self.assertEqual(r['skipped'], {'bad json': 1})

    def test_resumed_subagent_role_from_its_first_span_in_the_window(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(say(0, L(ds, 'start', step='audit', task='A1')), ev(1),
                                           say(25, L(ds, 'start', step='develop', task='A1')), ev(26)))
        self.assertEqual({x['role'] for x in r['roles']}, {'sergeant', 'developer'})
        # with no span inside the window, its first span overall decides
        r = self.json_of(self.resumed_tree(say(0, L(ds, 'start', step='structure-audit', task='G1')), ev(1),
                                           ev(25), ev(26)))
        self.assertEqual({x['role']: x['working'] / 60 for x in r['roles']},
                         {'sergeant': 20, 'structure auditor': 1})
        self.assertEqual([s['step'] for s in r['spans']], ['phase-3'])
        # the same when the old span was closed before the window
        r = self.json_of(self.resumed_tree(say(0, L(ds, 'start', step='audit', task='A1')), ev(1),
                                           say(2, L(ds, 'end', step='audit', task='A1')), ev(25), ev(26)))
        self.assertEqual({x['role'] for x in r['roles']}, {'sergeant', 'auditor'})
        self.assertEqual([s['step'] for s in r['spans']], ['phase-3'])

    def test_subagent_span_that_starts_before_the_window_keeps_its_start(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(say(15, L(ds, 'start', step='develop', task='A1', round=1)),
                                           *[ev(m) for m in range(16, 25)],
                                           say(25, L(ds, 'end', step='develop', task='A1', round=1))))
        span = [s for s in r['spans'] if s['step'] == 'develop']
        self.assertEqual([(s['start'], s['end'], s['unclosed'], s['inclusive'] / 60) for s in span],
                         [(ts(15)[:19] + 'Z', ts(25)[:19] + 'Z', False, 5)])  # only 20..25 is credited
        self.assertEqual(r['skipped'], {})  # its end is not a stray end
        self.assertEqual([(x['round'], x['inclusive'] / 60) for x in r['rounds']], [('1', 5)])

    def test_subagent_span_that_ends_after_the_window_is_not_unclosed(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(say(30, L(ds, 'start', step='audit', task='A1', round=1)),
                                           *[ev(m) for m in range(31, 45)],
                                           say(45, L(ds, 'end', step='audit', task='A1', round=1))))
        span = [s for s in r['spans'] if s['step'] == 'audit']
        self.assertEqual([(s['start'], s['end'], s['unclosed'], s['inclusive'] / 60) for s in span],
                         [(ts(30)[:19] + 'Z', ts(45)[:19] + 'Z', False, 10)])  # only 30..40 is credited

    def test_unclosed_old_pass_does_not_double_count_the_round(self):
        # round 1's audit end line was lost; the auditor is resumed for round 2 inside the window
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='audit', task='A1', round=1)), ev(1), ev(2), ev(3),
            say(25, L(ds, 'start', step='audit', task='A1', round=2)), *[ev(m) for m in range(26, 30)],
            say(30, L(ds, 'end', step='audit', task='A1', round=2))))
        self.assertEqual([(x['round'], x['inclusive'] / 60, x['unclosed']) for x in r['rounds']], [('2', 5, 0)])
        self.assertEqual({x['role']: x['working'] / 60 for x in r['roles']}, {'sergeant': 20, 'auditor': 5})

    def test_unclosed_old_pass_gives_no_role_or_task(self):
        # an old develop pass for another task, never ended, then an audit inside the window
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='develop', task='Z9', round=1)), ev(1), ev(3),
            say(25, L(ds, 'start', step='audit', task='A1', round=1)), ev(26), ev(27),
            say(28, L(ds, 'end', step='audit', task='A1', round=1))))
        self.assertEqual({x['role'] for x in r['roles']}, {'sergeant', 'auditor'})
        self.assertEqual([(x['task'], x['step']) for x in r['rounds']], [('A1', 'audit')])
        self.assertNotIn('Z9', [s['task'] for s in r['spans']])

    def test_subagent_span_that_only_touches_the_window_edge_is_left_out(self):
        # an audit that ended exactly at the window start, and one that starts exactly at its end
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(10, L(ds, 'start', step='audit', task='A1', round=1)), ev(11),
            say(20, L(ds, 'end', step='audit', task='A1', round=1)),
            say(25, L(ds, 'start', step='develop', task='A1', round=2)), ev(26),
            say(27, L(ds, 'end', step='develop', task='A1', round=2)),
            say(40, L(ds, 'start', step='audit', task='A1', round=2)), ev(41),
            say(42, L(ds, 'end', step='audit', task='A1', round=2))))
        self.assertEqual({x['role'] for x in r['roles']}, {'sergeant', 'developer'})
        self.assertEqual([(x['round'], x['step']) for x in r['rounds']], [('2', 'develop')])

    def test_unclosed_old_child_closes_before_the_window_when_its_parent_ends_inside(self):
        # an old 'work' Z9 pass ends inside the window; its child develop Z9 lost its end before the window
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='work', task='Z9')), say(1, L(ds, 'start', step='develop', task='Z9', round=1)),
            ev(2), *[ev(m) for m in range(25, 30)],
            say(25, L(ds, 'start', step='audit', task='A1', round=1)),
            say(29, L(ds, 'end', step='audit', task='A1', round=1)),
            say(30, L(ds, 'end', step='work', task='Z9'))))
        self.assertEqual([(x['task'], x['round'], x['step'], x['inclusive'] / 60, x['unclosed']) for x in r['rounds']],
                         [('A1', '1', 'audit', 4, 0)])
        self.assertNotIn('develop', [s['step'] for s in r['spans']])

    def test_unclosed_old_pass_closes_before_a_same_round_restart(self):
        # audit A1 r1 lost its end before the window; resumed, it logs the same start again at 25
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='audit', task='A1', round=1)), ev(1), ev(2), *[ev(m) for m in range(21, 25)],
            say(25, L(ds, 'start', step='audit', task='A1', round=1)), *[ev(m) for m in range(26, 30)],
            say(30, L(ds, 'end', step='audit', task='A1', round=1))))
        self.assertEqual([(x['round'], x['inclusive'] / 60, x['unclosed']) for x in r['rounds']], [('1', 5, 0)])
        self.assertEqual([(s['step'], s['start']) for s in r['spans'] if s['step'] == 'audit'],
                         [('audit', ts(25)[:19] + 'Z')])
        self.assertEqual({x['role']: x['working'] / 60 for x in r['roles']}, {'sergeant': 20, 'auditor': 9})

    def test_running_round_after_a_lost_old_end_keeps_its_time(self):
        # audit r1 lost its end before the window; the resumed audit r2 is still running at report time
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(0, L(ds, 'start', step='audit', task='A1', round=1)), ev(1), ev(2),
            say(25, L(ds, 'start', step='audit', task='A1', round=2)), *[ev(m) for m in range(26, 36)]))
        self.assertEqual([(x['round'], x['inclusive'] / 60, x['unclosed']) for x in r['rounds']], [('2', 10, 1)])

    def test_open_gate_after_a_lost_phase_end_keeps_its_wait(self):
        # s1 lost its phase-3 end (window 0..5); in s2, gate G4 is sent at 25 with no end line yet
        ds = 'squad'
        r = self.json_of({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-3', feature='f')), ev(1),
                              say(5, L(ds, 'start', step='note', feature='f')),
                              say(5, L(ds, 'end', step='note', feature='f'))),
            's2.jsonl': jsonl(say(20, L(ds, 'start', step='phase-4', feature='f')), ev(21),
                              say(25, L(ds, 'start', step='gate-G4', feature='f')), ev(26),
                              say(40, L(ds, 'end', step='phase-4', feature='f')))})
        self.assertEqual([(g['gate'], g['wait'] / 60, g['unclosed']) for g in r['gates']], [('gate-G4', 15, True)])

    def test_stray_end_before_the_window_is_not_counted(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(
            say(2, L(ds, 'end', step='develop', task='Z9')), ev(3),
            say(25, L(ds, 'end', step='read', task='A1')), ev(26)))
        self.assertEqual(r['skipped'], {'stray end': 1})  # only the one at 25

    def test_mtime_a_little_before_the_window_is_still_read(self):
        ds = 'squad'
        self.write(self.resumed_tree(say(21, L(ds, 'start', step='develop', task='A1')), ev(22),
                                     say(23, L(ds, 'end', step='develop', task='A1'))))
        skewed = (BASE + timedelta(minutes=20)).timestamp() - 60
        os.utime(self.path('s/subagents/agent-x.jsonl'), (skewed, skewed))
        r = json.loads(run('time-report', self.root, '--feature', 'f', '--json')[1])
        self.assertEqual(r['transcripts'], {'sessions': 1, 'subagents': 1})

    def test_subagent_written_before_the_window_is_not_read(self):
        ds = 'squad'
        self.write(self.resumed_tree(say(25, L(ds, 'start', step='develop', task='A1')), ev(26)))
        old = (BASE - timedelta(days=1)).timestamp()
        os.utime(self.path('s/subagents/agent-x.jsonl'), (old, old))
        code, out, _ = run('time-report', self.root, '--feature', 'f', '--json')
        self.assertEqual(json.loads(out)['transcripts'], {'sessions': 1, 'subagents': 0})

    def test_subagent_with_no_event_in_the_window_stays_out(self):
        ds = 'squad'
        r = self.json_of(self.resumed_tree(say(10, L(ds, 'start', step='develop', task='A1')), ev(11),
                                           'junk', ev(50), say(51, L(ds, 'end', step='develop', task='A1'))))
        self.assertEqual(r['transcripts'], {'sessions': 1, 'subagents': 0})
        self.assertEqual(r['skipped'], {})  # its bad line is not counted either

    def test_markdown_with_nothing_skipped(self):
        self.write({'s.jsonl': jsonl(say(0, L('a', 'start', feature='f')), ev(1))})
        out = run('time-report', self.root, '--feature', 'f')[1]
        self.assertIn('## Skipped lines\n\nNone.', out)

    def test_exit_codes(self):
        self.write({'s3.jsonl': feature_tree()['s3.jsonl']})
        code, out, err = run('time-report', self.root, '--feature', 'f')
        self.assertEqual((code, out), (1, ''))
        self.assertIn('no log lines for feature f', err)
        code, _, err = run('time-report', self.path('nope'), '--feature', 'f')
        self.assertEqual(code, 2)
        self.assertIn('no such folder', err)


M = 1000000
OPUS = 'claude-opus-5-5'  # $4 input, $20 output, $0.20 cache read per million


def use(inp=0, out=0, read=0, write=0, **extra):
    return dict(input_tokens=inp, output_tokens=out, cache_read_input_tokens=read,
                cache_creation_input_tokens=write, **extra)


def call(m, mid, usage, *lines, model=OPUS):
    """One assistant record of model call mid at minute m, with optional text lines."""
    rec = say(m, *lines)
    rec['message'].update(id=mid, model=model, usage=usage)
    return rec


def tok(rec):
    return {k: v for k, v in rec.items() if v and k != 'cost'}


class Tokens(unittest.TestCase):
    def test_price_of_normalizes_the_model_id(self):
        self.assertEqual(S.price_of(OPUS), (4, 20, 0.20))
        self.assertEqual(S.price_of('global.anthropic.claude-opus-5-5'), (4, 20, 0.20))  # platform prefix
        self.assertEqual(S.price_of('claude-opus-5-5[1m]'), (4, 20, 0.20))  # longest key wins over claude-opus-5
        self.assertEqual(S.price_of('claude-opus-5-6[1m]'), (4, 20, 0.20))
        self.assertEqual(S.price_of('claude-sonnet-5-6'), (2, 10, 0.10))
        self.assertEqual(S.price_of('claude-opus-5-20261101'), (5, 25, 0.50))  # dated id
        self.assertEqual(S.price_of('us.anthropic.claude-haiku-4-5@20251001'), (1, 5, 0.10))
        self.assertEqual(S.price_of('claude-sonnet-5:0'), (2, 10, 0.20))
        self.assertEqual(S.price_of('claude-opus-5-5-20261101'), (4, 20, 0.20))
        self.assertEqual(S.price_of('anthropic.claude-opus-4-6-v1:0'), (5, 25, 0.50))
        # a newer minor version is not priced as its parent
        for unknown in ('claude-opus-5-7', 'claude-sonnet-5-7', 'claude-fable-5-3', 'claude-opus-5-7[1m]',
                        'claude-opus-55', 'claude-opus', 'gpt-5', '', None, 7):
            self.assertIsNone(S.price_of(unknown), unknown)

    def test_call_tokens_and_cost(self):
        rec = S.call_tokens(S.Call(0, OPUS, use(M, M, M, 2 * M, cache_creation={
            'ephemeral_5m_input_tokens': M, 'ephemeral_1h_input_tokens': M})))
        self.assertEqual(tok(rec), {'input': M, 'cache_write_5m': M, 'cache_write_1h': M, 'cache_read': M,
                                    'output': M, 'total': 5 * M})
        self.assertAlmostEqual(rec['cost'], 4 + 5 + 8 + 0.2 + 20)  # writes are 1.25x and 2x input

    def test_cache_writes_fall_back_to_5_minutes(self):
        for split in (None, {}, 'x'):
            rec = S.call_tokens(S.Call(0, OPUS, use(write=M, cache_creation=split)))
            self.assertEqual(tok(rec), {'cache_write_5m': M, 'total': M}, split)
            self.assertAlmostEqual(rec['cost'], 5)
        rec = S.call_tokens(S.Call(0, OPUS, use(write=M, cache_creation={'ephemeral_1h_input_tokens': M})))
        self.assertEqual(tok(rec), {'cache_write_1h': M, 'total': M})

    def test_fast_mode_doubles_the_cost(self):
        self.assertAlmostEqual(S.call_tokens(S.Call(0, OPUS, use(M, M, speed='fast')))['cost'], 48)
        self.assertAlmostEqual(S.call_tokens(S.Call(0, OPUS, use(M, M, speed='standard')))['cost'], 24)

    def test_bad_usage_fields_count_as_zero(self):
        rec = S.call_tokens(S.Call(0, OPUS, {'input_tokens': '5', 'output_tokens': True, 'cache_read_input_tokens': -3,
                                             'cache_creation_input_tokens': 2.5}))
        self.assertEqual((rec['total'], rec['cost']), (0, 0))

    def test_unknown_model_counts_tokens_without_cost(self):
        rec = S.call_tokens(S.Call(0, 'mystery-1', use(10, 5)))
        self.assertEqual((rec['total'], rec['unpriced'], rec['cost']), (15, 15, 0))

    def charge(self, logs, calls, lo=-INF, hi=INF):
        sp = S.pair([(t, f, 600) for t, f in logs])[0]
        none, total = S.charge([S.Call(t, OPUS, use(n)) for t, n in calls], sp, lo, hi)
        return sp, none['total'], total['total']

    def test_innermost_span_gets_it_and_every_open_span_includes_it(self):
        logs = [(0, F('d', 'start', step='audit')), (60, F('logic-gap-review', 'start')),
                (180, F('logic-gap-review', 'end')), (240, F('d', 'end', step='audit'))]
        # at the start of audit, inside the review, at the review's end (outer gets it), after the audit
        (audit, lgr), none, total = self.charge(logs, [(0, 1), (60, 10), (120, 100), (180, 1000), (240, 10000)])
        self.assertEqual((audit['tok_ex']['total'], audit['tok_in']['total']), (1001, 1111))
        self.assertEqual((lgr['tok_ex']['total'], lgr['tok_in']['total']), (110, 110))
        self.assertEqual((none, total), (10000, 11111))

    def test_calls_outside_the_window_are_left_out_and_idle_gaps_count(self):
        logs = [(0, F('a', 'start')), (3000, F('a', 'end'))]
        (a,), none, total = self.charge(logs, [(-1, 1), (0, 10), (2900, 100), (3001, 1000)], lo=0, hi=3000)
        self.assertEqual((a['tok_ex']['total'], none, total), (110, 0, 110))  # 2900 s sits in a 48-min gap

    def test_same_start_time_newest_span_is_innermost(self):
        logs = [(0, F('a', 'start')), (0, F('b', 'start'))]
        (a, b), _, _ = self.charge(logs, [(0, 5)])
        self.assertEqual((a['tok_ex']['total'], b['tok_ex']['total'], a['tok_in']['total']), (0, 5, 5))

    def test_time_and_tokens_pick_the_same_innermost_span(self):
        # credit() and charge() each decide the innermost open span on their own; at every instant
        # the span that gets the time must be the span that gets the tokens (exclusive and inclusive).
        cases = {
            'nested': ([(0, F('d', 'start', step='audit')), (60, F('logic-gap-review', 'start')),
                        (180, F('logic-gap-review', 'end')), (240, F('d', 'end', step='audit'))],
                       [0, 0, 1, 1, 0, 0, None, None]),
            'same start': ([(0, F('a', 'start')), (0, F('b', 'start')), (120, F('b', 'end')), (180, F('a', 'end'))],
                           [1, 1, 0, 0, None, None]),
            'zero length': ([(0, F('a', 'start')), (60, F('z', 'start')), (60, F('z', 'end')), (180, F('a', 'end'))],
                            [0, 0, 0, 0, None, None]),
        }
        for name, (logs, want) in cases.items():
            winners = []
            for a in sorted({t for t, _ in logs} | {t + 30 for t, _ in logs}):  # each log time and between them
                sp = S.pair([(t, f, 600) for t, f in logs])[0]
                S.credit([a, a + 1], sp, 300, -INF, INF)
                S.charge([S.Call(a, OPUS, use(1))], sp, -INF, INF)
                timed = [k for k, s in enumerate(sp) if s['exclusive']]
                self.assertEqual(timed, [k for k, s in enumerate(sp) if s['tok_ex']['total']], (name, a))
                self.assertEqual([k for k, s in enumerate(sp) if s['inclusive']],
                                 [k for k, s in enumerate(sp) if s['tok_in']['total']], (name, a))
                winners += timed or [None]
            self.assertEqual(winners, want, name)  # the cases really cover the rule, not just agree


class ReadCalls(TempTree):
    def test_one_call_per_message_id(self):
        body = jsonl(
            call(0, 'm1', use(10)), call(0, 'm1', use(10), 'second record of m1'),
            call(1, 'm2', use(20), model='<synthetic>'),
            call(2, '', use(30)), call(3, 'm3', 'not a dict'), call(4, 'm3', use(40)),
            {'type': 'user', 'timestamp': ts(5), 'message': {'id': 'm4', 'usage': use(50)}},
            {'type': 'assistant', 'timestamp': ts(6), 'message': {'usage': use(60)}},
            {'type': 'assistant', 'message': {'id': 'm5', 'usage': use(70)}},  # no timestamp
            call(7, 'm6', use(80), L('a', 'start')))
        path = self.write({'a.jsonl': body}) + '/a.jsonl'
        calls = []
        times, logs, _ = S.read(path, calls=calls)
        self.assertEqual([(c.time, c.model, c.usage['input_tokens']) for c in calls],
                         [(times[0], OPUS, 10), (S.stamp(ev(4)), OPUS, 40), (S.stamp(ev(7)), OPUS, 80)])
        self.assertEqual(len(logs), 1)
        self.assertEqual(S.read(path, marked_only=True)[0], [S.stamp(ev(7))])  # the fast scan is unchanged


def token_tree():
    """Session s (window 0..20 min) with a developer subagent and an unlabeled one."""
    ds = 'squad'
    return {
        's.jsonl': jsonl(
            call(-5, 'x0', use(M)),  # before the window
            call(0, 's1', use(10), L(ds, 'start', step='phase-4', feature='f')), call(0, 's1', use(10)),
            call(2, 's2', use(20)),
            call(4, 's3', use(40), L(ds, 'end', step='phase-4', feature='f')),  # the end line's call: no span
            call(6, 's4', use(30), model='mystery-1'),
            say(20, L(ds, 'start', step='gate-G1', feature='f'), L(ds, 'end', step='gate-G1', feature='f')),
            call(25, 'x1', use(M))),  # after the window
        's/subagents/agent-dev.jsonl': jsonl(
            call(5, 'd1', use(100), L(ds, 'start', step='develop', task='A1', round=1)),
            call(6, 'd2', use(200), L(ds, 'start', step='read')), call(7, 'd3', use(300, 2 * M)),
            call(8, 'd4', use(400), L(ds, 'end', step='read')),
            call(9, 'd5', use(500), L(ds, 'end', step='develop', task='A1', round=1)), call(10, 'd6', use(600))),
        's/subagents/agent-other.jsonl': jsonl(call(11, 'o1', use(7), 'hello'), ev(12)),
    }


class TokenReport(TempTree):
    def report(self, files, *args):
        code, out, err = run('time-report', self.write(files), '--feature', 'f', *args)
        self.assertEqual(code, 0, err)
        return out

    def test_json_tables(self):
        r = json.loads(self.report(token_tree(), '--json'))
        self.assertEqual(tok(r['tokens']), {'input': 2207, 'output': 2 * M, 'total': 2 * M + 2207,
                                            'unpriced': 30})
        skills = {(x['skill'], x['step']): x['tokens']['total'] for x in r['skills']}
        self.assertEqual(skills, {('squad', 'phase-4'): 30, ('squad', 'gate-G1'): 0, ('squad', 'develop'): 500,
                                  ('squad', 'read'): 2 * M + 500, ('(no span)', 'developer'): 1100,
                                  ('(no span)', 'sergeant'): 70, ('(no span)', 'other'): 7})
        # the "(no span)" rows come after the timed rows, most tokens first
        self.assertEqual([x['step'] for x in r['skills'][-3:]], ['developer', 'sergeant', 'other'])
        nospan = r['skills'][-1]
        self.assertEqual((nospan['skill'], nospan['exclusive'], nospan['spans'], nospan['unclosed']),
                         ('(no span)', 0, 0, 0))
        self.assertEqual({x['role']: x['tokens']['total'] for x in r['roles']},
                         {'sergeant': 100, 'developer': 2 * M + 2100, 'other': 7})
        self.assertEqual([(x['step'], x['tokens']['total']) for x in r['rounds']], [('develop', 2 * M + 1000)])
        span = next(s for s in r['spans'] if s['step'] == 'develop')
        self.assertEqual((span['tokens']['total'], span['tokens_inclusive']['total']), (500, 2 * M + 1000))
        self.assertAlmostEqual(r['tokens']['cost'], (2207 - 30) * 4 / M + 40)  # the mystery call has no cost
        self.assertNotIn('tokens', r['totals'])

    def test_markdown_columns_and_note(self):
        out = self.report(token_tree())
        for want in ['| Elapsed | Working | Idle | Agent hours | Tokens | Est. cost |',
                     '| squad | read | 2.0 min | 1 | 0 | 2.0M | $40.00 |',
                     '| (no span) | developer | - | 0 | 0 | 1100 | $0.00 |',
                     '| Role | Agents | Working | % time | Tokens | Est. cost | % cost |\n|---|---|---|---|---|---|---|\n',
                     # shares of the role rows: time 6, 5 and 1 of 12 min; nearly all the cost is the developer's
                     '| sergeant | 1 | 6.0 min | 50% | 100 | $0.00* | <1% |',
                     '| developer | 1 | 5.0 min | 42% | 2.0M | $40.01 | 100% |',
                     '| other | 1 | 1.0 min | 8% | 7 | $0.00 | <1% |',
                     '| A1 | 1 | develop | 4.0 min | 1 | 0 | 2.0M | $40.00 |',
                     'Est. cost uses list prices built into the script; the real bill depends on the platform and plan. '
                     "30 tokens are from models with no price and have no cost (* part of the row's tokens have no "
                     'price).']:
            self.assertIn(want, out)

    def test_mixed_priced_row_shows_partial_cost(self):
        ds = 'squad'
        out = self.report({'s.jsonl': jsonl(call(0, 's1', use(M), L(ds, 'start', step='p', feature='f')),
                                            call(1, 's2', use(M), model='mystery-1'),
                                            say(2, L(ds, 'end', step='p', feature='f')))})
        self.assertIn('| squad | p | 2.0 min | 1 | 0 | 2.0M | $4.00* |', out)
        self.assertIn('| 2.0 min | 2.0 min | 0.0 min | 0.03 h | 2.0M | $4.00* |', out)

    def test_all_unpriced_row_shows_no_cost(self):
        ds = 'squad'
        out = self.report({'s.jsonl': jsonl(call(0, 's1', use(99999), L(ds, 'start', step='p', feature='f'),
                                                  model='mystery-1'), ev(1),
                                             say(2, L(ds, 'end', step='p', feature='f')))})
        self.assertIn('| squad | p | 2.0 min | 1 | 0 | 99999 | - |', out)
        out = self.report({'s.jsonl': jsonl(say(0, L(ds, 'start', step='p', feature='f')),
                                            say(1, L(ds, 'end', step='p', feature='f')))})
        self.assertIn('| squad | p | 1.0 min | 1 | 0 | 0 | $0.00 |', out)  # no calls: zero, not "-", no "*"
        self.assertNotIn('(no span)', out)
        self.assertNotIn('no price', out)

    def test_resumed_session_charges_the_carried_over_phase(self):
        ds = 'squad'
        r = json.loads(self.report({
            's1.jsonl': jsonl(say(0, L(ds, 'start', step='phase-2', feature='f')), ev(1),
                              say(2, L(ds, 'start', step='gate-G2', feature='f'))),
            's2.jsonl': jsonl(call(30, 'r1', use(5), L(ds, 'end', step='gate-G2', feature='f')),
                              call(31, 'r2', use(50)),
                              call(33, 'r3', use(500), L(ds, 'end', step='phase-2', feature='f')))}, '--json'))
        self.assertEqual({s['step']: s['tokens']['total'] for s in r['spans']}, {'phase-2': 55, 'gate-G2': 0})
        self.assertEqual(r['skills'][-1], {'skill': '(no span)', 'step': 'sergeant', 'exclusive': 0, 'spans': 0,
                                           'unclosed': 0, 'tokens': r['skills'][-1]['tokens']})
        self.assertEqual(r['skills'][-1]['tokens']['total'], 500)

    def test_claude_code_report_has_no_kiro_keys(self):
        r = json.loads(self.report(token_tree(), '--json'))
        for key in ('kiro', 'credit_check', 'credits'):
            self.assertNotIn(key, r)
        self.assertNotIn('Credits', self.report(token_tree()))

    def test_claude_code_json_has_no_credit_keys_at_any_depth(self):
        code, out, _ = run('time-report', self.write(token_tree()), '--feature', 'f', '--json')
        self.assertEqual(code, 0)
        self.assertNotIn('credit', out)
        self.assertNotIn('auxiliary', out)


def kiro(m, payload):
    """One Kiro record at minute m."""
    return {'id': f'r{m}', 'timestamp': ts(m), 'payload': payload}


def ksay(m, *lines, op='Say'):
    return kiro(m, {'type': 'assistant', 'content': '\n'.join(lines), 'operationType': op})


def split(m, main=0, delegated=0, auxiliary=0):
    return kiro(m, {'type': 'session_metadata', 'key': 'creditSplit',
                    'value': {'main': main, 'delegated': delegated, 'auxiliary': auxiliary}})


def turn(m, *usage, unit='credit'):
    return kiro(m, {'type': 'usage_summary', 'promptTurnSummaries': [{'unit': unit, 'usage': u} for u in usage]})


def kiro_tree():
    """Kiro session h/sess_1 (window 0..20 min), with a developer whose first line is `read` and an auditor.

    In the window: main rises 0.25 (phase-4), 1.0 (phase-4) and 0.5 (at phase-4's end: no span); delegated
    4.0 at 2 (dev's read), 2.0 at 6 (a tie: dev with no span, aud's logic-gap-review) and 0.5 at 7 (aud's
    audit); auxiliary 0.25. Outside it: main 1.0 and auxiliary 0.5 before, main 7.25 after."""
    ds, s = 'squad', 'h/sess_1/'
    return {
        s + 'messages.jsonl': jsonl(
            split(-5, 1.0, 0, 0.5),
            ksay(0, L(ds, 'start', step='phase-4', feature='f')), split(0, 1.25, 0, 0.5),
            ksay(1, L(ds, 'start', step='bogus', feature='f'), op='Reasoning'),
            kiro(1, {'type': 'tool_result', 'content': L(ds, 'start', step='tool', feature='f')}),
            kiro(1, {'type': 'sub_agent_start', 'subSessionId': 'dev', 'prompt': L(ds, 'start', step='p', feature='f')}),
            kiro(1, {'type': 'user', 'content': L(ds, 'start', step='u', feature='f')}),
            split(2, 2.25, 4, 0.5),
            ksay(4, L(ds, 'end', step='phase-4', feature='f')), split(4, 2.75, 4, 0.75),
            turn(5, 2.0),
            split(6, 2.75, 6, 0.75), split(7, 2.75, 6.5, 0.75),
            kiro(10, {'type': 'sub_agent_complete', 'subSessionId': 'dev',
                      'response': L(ds, 'end', step='p', feature='f')}),
            ksay(20, L(ds, 'start', step='gate-G1', feature='f'), L(ds, 'end', step='gate-G1', feature='f')),
            kiro(21, {'type': 'usage_summary', 'promptTurnSummaries': [{'unit': 'credit', 'usage': 3.0},
                                                                       {'unit': 'token', 'usage': 99}]}),
            split(25, 10, 6.5, 0.75)),
        s + 'sub-executions/dev.jsonl': jsonl(
            ksay(1, L(ds, 'start', step='read', task='A1', round=1)), ksay(2, 'thinking', op='Reasoning'),
            ksay(3, L(ds, 'end', step='read', task='A1', round=1)),
            ksay(5, L(ds, 'end', step='develop', task='A1', round=1)), ksay(6, 'done')),
        s + 'sub-executions/aud.jsonl': jsonl(
            ksay(5, L(ds, 'start', step='audit', task='A1', round=1)), ksay(6, L('logic-gap-review', 'start')),
            ksay(7, L('logic-gap-review', 'end')), ksay(8, L(ds, 'end', step='audit', task='A1', round=1))),
        s + 'session.json': '{}',
        'h/sess_2/session.json': '{}',  # a session with no messages.jsonl
        'h/cli/x.history': 'not a session\n',
    }


class KiroFind(TempTree):
    def test_root_and_hash_folder_forms(self):
        self.write(kiro_tree())
        want = [self.path('h/sess_1/messages.jsonl')]
        self.assertEqual(S.main_paths(self.root), (want, True))
        self.assertEqual(S.main_paths(self.path('h')), (want, True))
        for folder in (self.root, self.path('h')):
            code, out, err = run('time-report', folder, '--feature', 'f', '--json')
            self.assertEqual(code, 0, err)
            self.assertEqual(json.loads(out)['credits'], 8.5)

    def test_claude_code_folder_stays_claude_code(self):
        self.write({'a.jsonl': jsonl(ev(0)), 'sess_1/messages.jsonl': jsonl(ev(0))})
        self.assertEqual(S.main_paths(self.root), ([self.path('a.jsonl')], False))
        self.assertEqual(S.main_paths(self.path('nope')), ([], False))

    def test_sub_paths(self):
        self.write({'s.jsonl': '', 's/subagents/agent-1.jsonl': '', 's/subagents/other.jsonl': '',
                    'sess_1/messages.jsonl': '', 'sess_1/sub-executions/b.jsonl': '',
                    'sess_1/sub-executions/a.jsonl': '', 'sess_1/sub-executions/a.txt': ''})
        self.assertEqual(S.sub_paths(self.path('s.jsonl')), [self.path('s/subagents/agent-1.jsonl')])
        self.assertEqual(S.sub_paths(self.path('sess_1/messages.jsonl')),
                         [self.path('sess_1/sub-executions/a.jsonl'), self.path('sess_1/sub-executions/b.jsonl')])


class KiroRead(TempTree):
    def test_only_say_text_counts(self):
        log = L('a', 'start')
        self.assertEqual(S.texts(ksay(0, log)), [log])
        for rec in (ksay(0, log, op='Reasoning'), kiro(0, {'type': 'tool_result', 'content': log}),
                    kiro(0, {'type': 'sub_agent_start', 'prompt': log}),
                    kiro(0, {'type': 'sub_agent_complete', 'response': log}), kiro(0, {'type': 'user', 'content': log}),
                    kiro(0, {'type': 'assistant', 'operationType': 'Say', 'content': ['x']}), kiro(0, 'odd')):
            self.assertEqual(S.texts(rec), [], rec)
        times, logs, skipped = S.read(self.write({'m.jsonl': jsonl(*kiro_tree()['h/sess_1/messages.jsonl']
                                                                   .splitlines(), 'bad')}) + '/m.jsonl')
        self.assertEqual([f['step'] for _, f in logs], ['phase-4', 'phase-4', 'gate-G1', 'gate-G1'])
        self.assertEqual(skipped, {'bad json': 1})


class KiroCredits(TempTree):
    def credits(self, *recs):
        return S.kiro_credits(self.write({'m.jsonl': jsonl(*recs)}) + '/m.jsonl')

    def test_rises_of_each_running_total(self):
        main, delegated, aux, check = self.credits(
            split(0, 1, 0, 0.5), 'bad json creditSplit', ksay(1, 'creditSplit'),
            split(2, 3, 2, 0.5), split(3, 3, 2.5, 1))
        self.assertEqual([(c.time, c.model, c.usage) for c in main],
                         [(S.stamp(ev(0)), None, 1), (S.stamp(ev(2)), None, 2)])
        self.assertEqual(delegated, [(S.stamp(ev(2)), 2), (S.stamp(ev(3)), 0.5)])
        self.assertEqual(aux, [(S.stamp(ev(0)), 0.5), (S.stamp(ev(3)), 0.5)])
        self.assertEqual(check, (0.0, 0))  # no usage_summary yet: the value at the last summary is 0

    def test_a_fall_or_a_value_that_is_not_a_number_is_no_rise(self):
        main, _, _, check = self.credits(split(0, 2), split(1, 1), split(2, 3), split(3, '9'), split(4, True),
                                         split(5, None), kiro(6, {'type': 'session_metadata', 'key': 'creditSplit',
                                                                  'value': {}}),
                                         kiro(7, {'type': 'session_metadata', 'key': 'creditSplit', 'value': 'x'}),
                                         {'payload': {'type': 'session_metadata', 'key': 'creditSplit',
                                                      'value': {'main': 50}}})  # no timestamp
        self.assertEqual([c.usage for c in main], [2, 1])  # 1 is a fall; 3 rises 1 above the highest value, 2
        self.assertEqual(check, (0.0, 0))

    def test_turn_sum_and_no_credit_data(self):
        _, _, _, check = self.credits(turn(0, 1.5, 0.25), turn(1, 7, unit='token'), turn(2, 'x', True, None),
                                      kiro(3, {'type': 'usage_summary', 'promptTurnSummaries': 'x'}),
                                      kiro(4, {'type': 'usage_summary', 'promptTurnSummaries': ['x']}))
        self.assertEqual(check, (1.75, None))  # no creditSplit at all

    def test_assistant_times(self):
        path = self.write({'s.jsonl': jsonl(ksay(3, 'a'), ksay(1, 'b', op='Reasoning'), 'junk', '[1]',
                                            kiro(2, {'type': 'tool_result', 'content': 'x'}),
                                            {'payload': {'type': 'assistant'}})}) + '/s.jsonl'
        self.assertEqual(S.assistant_times(path), [S.stamp(ev(1)), S.stamp(ev(3))])

    def test_assign_to_the_nearest_subagent_and_split_a_tie(self):
        subs = {'a': [0, 10, 20], 'b': [14], 'c': []}
        given, none = S.assign([(9, 1.0), (12, 2.0), (16, 3.0), (30, 4.0), (-5, 5.0)], subs)  # 12: a tie
        self.assertEqual({p: [(c.time, c.usage) for c in v] for p, v in given.items()},
                         {'a': [(9, 1.0), (12, 1.0), (30, 4.0), (-5, 5.0)], 'b': [(12, 1.0), (16, 3.0)], 'c': []})
        self.assertEqual(none, [])
        given, none = S.assign([(9, 1.0)], {'c': []})
        self.assertEqual((given, [(c.time, c.usage) for c in none]), ({'c': []}, [(9, 1.0)]))

    def test_kiro_value(self):
        rec = S.kiro_value(S.Call(0, None, 1.5))
        self.assertEqual((rec['cost'], rec['total'], rec['input']), (1.5, 0, 0))

    def test_assign_bisect_edges(self):
        # before all, after all, on a record, a three-way tie, and an empty times list next to a real one
        subs = {'a': [10, 20], 'b': [30], 'c': [40], 'd': []}
        given, none = S.assign([(0, 1.0), (50, 2.0), (20, 3.0), (25, 3.0), (35, 6.0)], subs)
        self.assertEqual({p: [(c.time, c.usage) for c in v] for p, v in given.items()},
                         {'a': [(0, 1.0), (20, 3.0), (25, 1.5)], 'b': [(25, 1.5), (35, 3.0)],
                          'c': [(50, 2.0), (35, 3.0)], 'd': []})
        self.assertEqual(none, [])
        self.assertEqual(S.assign([], {'a': [1]}), ({'a': []}, []))
        self.assertEqual(S.assign([(1, 1.0)], {})[0], {})

    def test_assign_ties_at_the_list_edges_and_on_both_sides(self):
        # final-R1: the merged list walks left and right from the bisect point while the distance is exactly
        # the best one; a subagent with records on both sides, or twice at one time, gets one share
        def shares(delegated, subs):
            return {p: [(c.time, c.usage) for c in v] for p, v in S.assign(delegated, subs)[0].items()}
        self.assertEqual(shares([(-5, 2.0), (99, 4.0)], {'a': [0, 9], 'b': [0, 9]}),
                         {'a': [(-5, 1.0), (99, 2.0)], 'b': [(-5, 1.0), (99, 2.0)]})  # before all, after all
        self.assertEqual(shares([(0, 2.0), (10, 2.0)], {'a': [0, 10], 'b': [0, 0, 10], 'c': [1, 9]}),
                         {'a': [(0, 1.0), (10, 1.0)], 'b': [(0, 1.0), (10, 1.0)], 'c': []})  # exact hits
        self.assertEqual(shares([(5, 3.0)], {'a': [3], 'b': [7], 'c': [3, 7], 'd': [2, 8]}),
                         {'a': [(5, 1.0)], 'b': [(5, 1.0)], 'c': [(5, 1.0)], 'd': []})  # both sides


class KiroReport(TempTree):
    def report(self, files, *args):
        code, out, err = run('time-report', self.write(files), '--feature', 'f', *args)
        self.assertEqual(code, 0, err)
        return out

    def test_json_tables(self):
        r = json.loads(self.report(kiro_tree(), '--json'))
        self.assertEqual(r['window'], {'start': ts(0)[:19] + 'Z', 'end': ts(20)[:19] + 'Z'})  # no copies counted
        self.assertEqual(r['transcripts'], {'sessions': 1, 'subagents': 2})
        self.assertEqual((r['kiro'], r['credits']), (True, 8.5))
        self.assertEqual({(x['skill'], x['step']): x['credits'] for x in r['skills']},
                         {('squad', 'phase-4'): 1.25, ('squad', 'gate-G1'): 0, ('squad', 'read'): 4.0,
                          ('squad', 'audit'): 0.5, ('logic-gap-review', '-'): 1.0, ('(no span)', 'developer'): 1.0,
                          ('(no span)', 'sergeant'): 0.5, ('(auxiliary)', '-'): 0.25})
        # the "(no span)" rows come after the timed rows, most credits first, then the auxiliary row
        self.assertEqual([(x['skill'], x['step']) for x in r['skills'][-3:]],
                         [('(no span)', 'developer'), ('(no span)', 'sergeant'), ('(auxiliary)', '-')])
        self.assertEqual({x['role']: (x['agents'], x['credits']) for x in r['roles']},
                         {'sergeant': (1, 1.75), 'developer': (1, 5.0), 'auditor': (1, 1.5)})
        self.assertEqual([(x['task'], x['step'], x['credits']) for x in r['rounds']], [('A1', 'audit', 1.5)])
        span = next(s for s in r['spans'] if s['step'] == 'audit')
        self.assertEqual((span['credits'], span['credits_inclusive']), (0.5, 1.5))
        # main + delegated at the last usage_summary (minute 21), not after the main rise at 25
        self.assertEqual(r['credit_check'], [{'session': 'h/sess_1/messages.jsonl', 'turn_sum': 5.0,
                                              'running_total': 9.25}])
        self.assertEqual(r['skipped'], {'stray end': 1})  # the developer's develop end
        self.assertNotIn('tokens', json.dumps(r))
        # the Reasoning, tool_result, sub_agent_start and user copies open no span
        self.assertFalse({'bogus', 'tool', 'p', 'u'} & {s['step'] for s in r['spans']})

    def test_markdown_columns_and_note(self):
        out = self.report(kiro_tree())
        for want in ['| Elapsed | Working | Idle | Agent hours | Credits |\n|---|---|---|---|---|\n',
                     '| 20.0 min | 10.0 min | 10.0 min | 0.30 h | 8.50 |',
                     '| Skill | Step | Time | Spans | Unclosed | Credits |\n|---|---|---|---|---|---|\n',
                     '| squad | read | 2.0 min | 1 | 0 | 4.00 |', '| (no span) | developer | - | 0 | 0 | 1.00 |',
                     '| (auxiliary) | - | - | 0 | 0 | 0.25 |',
                     '| Role | Agents | Working | % time | Credits | % credits |\n|---|---|---|---|---|---|\n',
                     # shares of the role rows: time 10, 5 and 3 of 18 min; credits 1.75, 5 and 1.5 of 8.25
                     # (the 0.25 auxiliary credits are in no role)
                     '| sergeant | 1 | 10.0 min | 56% | 1.75 | 21% |', '| developer | 1 | 5.0 min | 28% | 5.00 | 61% |',
                     '| auditor | 1 | 3.0 min | 17% | 1.50 | 18% |',
                     '| Task | Round | Step | Time | Spans | Unclosed | Credits |\n|---|---|---|---|---|---|---|\n',
                     '| A1 | 1 | audit | 3.0 min | 1 | 0 | 1.50 |',
                     "Credits come from Kiro's running credit totals, one rise per model call. A subagent's credits go "
                     'to the subagent with the nearest record. Check for h/sess_1/messages.jsonl: its turns add up to '
                     '5.00 credits, its running totals to 9.25.']:
            self.assertIn(want, out)
        for gone in ('Tokens', 'Est. cost', 'No credit data'):
            self.assertNotIn(gone, out)

    def test_check_line_only_when_the_totals_differ(self):
        ds = 'squad'
        out = self.report({'sess_1/messages.jsonl': jsonl(
            ksay(0, L(ds, 'start', step='p', feature='f')), split(1, 2.0), turn(1, 1.995),
            ksay(2, L(ds, 'end', step='p', feature='f')))})
        self.assertIn('| squad | p | 2.0 min | 1 | 0 | 2.00 |', out)
        self.assertNotIn('Check for', out)  # 0.005 apart

    def test_no_check_line_mid_turn(self):
        # the report runs inside a turn: creditSplit already holds credits that no usage_summary covers yet
        ds = 'squad'
        files = {'sess_1/messages.jsonl': jsonl(
            ksay(0, L(ds, 'start', step='p', feature='f')), split(1, 2.0, 0.5), turn(2, 2.5),
            split(3, 3.0, 1.5), ksay(4, L(ds, 'end', step='p', feature='f')))}
        r = json.loads(self.report(files, '--json'))
        self.assertEqual(r['credit_check'][0]['running_total'], 2.5)
        self.assertEqual(r['credits'], 4.5)  # the credits themselves still count up to the last rise
        self.assertNotIn('Check for', self.report(files))

    def test_no_check_line_before_the_first_turn_ends(self):
        # the session's first turn is still running: credits but no usage_summary yet
        ds = 'squad'
        files = {'sess_1/messages.jsonl': jsonl(ksay(0, L(ds, 'start', step='p', feature='f')), split(1, 2.0, 0.5),
                                                ksay(2, L(ds, 'end', step='p', feature='f')))}
        r = json.loads(self.report(files, '--json'))
        self.assertEqual((r['credit_check'][0]['turn_sum'], r['credit_check'][0]['running_total'], r['credits']),
                         (0, 0, 2.5))
        out = self.report(files)
        self.assertNotIn('Check for', out)
        self.assertNotIn('No credit data', out)

    def test_a_rise_takes_the_time_of_the_record_just_after_it(self):
        # each rise is written 2 ms before the first record of the call it pays for, as Kiro does
        def at(m, ms, rec):
            return dict(rec, timestamp=(BASE + timedelta(minutes=m, milliseconds=ms)).isoformat())
        ds = 'squad'
        r = json.loads(self.report({
            'sess_1/messages.jsonl': jsonl(
                ksay(0, L(ds, 'start', step='p', feature='f')),
                at(1, -2, split(0, 1)), ksay(1, L(ds, 'start', step='q', feature='f')),  # start: the new span
                at(3, -2, split(0, 3)), ksay(3, L(ds, 'end', step='q', feature='f')),  # end: the outer span
                at(5, -2, split(0, 3, 4)),  # delegated: the subagent's develop start, 2 ms later
                at(8, -2000, split(0, 3.5, 4)),  # the end line is 2 s away, beyond SNAP: it keeps its time, in p
                ksay(8, L(ds, 'end', step='p', feature='f'))),
            'sess_1/sub-executions/x.jsonl': jsonl(
                ksay(4, 'hi'), ksay(5, L(ds, 'start', step='develop', task='A1')), ksay(7, 'work'),
                ksay(7.5, L(ds, 'end', step='develop', task='A1')))}, '--json'))
        self.assertEqual({s['step']: s['credits'] for s in r['spans']}, {'p': 2.5, 'q': 1, 'develop': 4})
        self.assertEqual({x['role']: x['credits'] for x in r['roles']}, {'sergeant': 3.5, 'developer': 4})

    def test_at_record(self):
        c = S.Call(10, None, 1.0)
        self.assertEqual(S.at_record([c], [9, 10.5, 11]), [c._replace(time=10.5)])
        self.assertEqual(S.at_record([c], [9.5, 10.5]), [c._replace(time=10.5)])  # a tie: the later record
        self.assertEqual(S.at_record([c], [9.999, 10.002]), [c._replace(time=10.002)])  # after wins over nearer
        self.assertEqual(S.at_record([c], [9, 10, 10.5]), [c])  # a record at the rise's own time
        self.assertEqual(S.at_record([c], [9.5, 11.5]), [c._replace(time=9.5)])  # none after within SNAP
        self.assertEqual(S.at_record([c], [8.9, 11.1]), [c])  # none within SNAP
        self.assertEqual(S.at_record([c], []), [c])
        self.assertEqual((S.nearest([], 1), S.nearest([5], 1), S.nearest([1, 5], 9)), (None, 5, 5))

    def test_no_credit_data(self):
        ds = 'squad'
        out = self.report({'sess_1/messages.jsonl': jsonl(ksay(0, L(ds, 'start', step='p', feature='f')),
                                                          ksay(2, L(ds, 'end', step='p', feature='f')))})
        self.assertIn('| 2.0 min | 2.0 min | 0.0 min | 0.03 h | 0.00 |', out)
        self.assertIn('No credit data was found in sess_1/messages.jsonl.', out)
        self.assertNotIn('(no span)', out)
        self.assertNotIn('(auxiliary)', out)

    def test_delegated_credit_with_no_subagent_goes_to_other(self):
        ds = 'squad'
        r = json.loads(self.report({'sess_1/messages.jsonl': jsonl(
            ksay(0, L(ds, 'start', step='p', feature='f')), split(1, 1, 2), split(3, 1, 7),
            ksay(2, L(ds, 'end', step='p', feature='f')))}, '--json'))  # the rise at 3 is after the window
        self.assertEqual({x['role']: (x['agents'], x['credits']) for x in r['roles']},
                         {'sergeant': (1, 1), 'other': (0, 2)})
        self.assertEqual(r['skills'][-1], {'skill': '(no span)', 'step': 'other', 'exclusive': 0, 'spans': 0,
                                           'unclosed': 0, 'credits': 2})
        self.assertEqual(r['credits'], 3)

    def test_delegated_and_auxiliary_credits_outside_the_window_drop_out(self):
        ds = 'squad'
        r = json.loads(run('time-report', self.write({
            'sess_1/messages.jsonl': jsonl(
                split(-3, 0, 5, 1), ksay(0, L(ds, 'start', step='phase-4', feature='f')), split(2, 1, 7, 1.5),
                ksay(10, L(ds, 'end', step='phase-4', feature='f')), turn(11, 8.0), split(12, 1, 20, 4)),
            'sess_1/sub-executions/x.jsonl': jsonl(
                ksay(-3, 'old'), ksay(1, L(ds, 'start', step='develop', task='A1')), ksay(2, 'work'),
                ksay(9, L(ds, 'end', step='develop', task='A1')), ksay(12, 'late'))}),
            '--feature', 'f', '--json')[1])
        # in the window: main 1, delegated 2 (at 2), auxiliary 0.5; before and after it: nothing counts
        self.assertEqual(r['credits'], 3.5)
        self.assertEqual({x['role']: x['credits'] for x in r['roles']}, {'sergeant': 1, 'developer': 2})
        self.assertEqual([(x['task'], x['step'], x['credits']) for x in r['rounds']], [('A1', 'develop', 2)])
        # the check is for the whole session (the delegated 5 before the window counts), as it stood at its
        # last usage_summary: the rise at 12 comes after it, in a turn that has not ended (round-2 rule)
        self.assertEqual((r['credit_check'][0]['turn_sum'], r['credit_check'][0]['running_total']), (8.0, 8))
        self.assertNotIn('Check for', run('time-report', self.root, '--feature', 'f')[1])

    def test_kiro_json_has_no_token_fields_at_any_depth(self):
        out = run('time-report', self.write(kiro_tree()), '--feature', 'f', '--json')[1]
        for word in ('tokens', 'cache_read', 'unpriced', 'input', 'output'):
            self.assertNotIn(word, out)

    def test_a_rise_snaps_across_the_window_edges(self):
        # round 2: the call that writes the first line has its rise 2 ms before the window; it counts, in the
        # first span. A rise 2 ms before the last line is the next call's when that call starts after the
        # window: it snaps out and drops.
        def at(m, ms, rec):
            return dict(rec, timestamp=(BASE + timedelta(minutes=m, milliseconds=ms)).isoformat())
        ds = 'squad'
        r = json.loads(run('time-report', self.write({'sess_1/messages.jsonl': jsonl(
            at(0, -2, split(0, 1)), ksay(0, L(ds, 'start', step='p', feature='f')),
            at(2, -2, split(0, 3)), ksay(2, L(ds, 'end', step='p', feature='f')),
            at(2, 40, split(0, 7)), at(2, 42, ksay(2, 'after the window')))}), '--feature', 'f', '--json')[1])
        self.assertEqual({s['step']: s['credits'] for s in r['spans']}, {'p': 1})
        self.assertEqual(r['skills'][-1], {'skill': '(no span)', 'step': 'sergeant', 'exclusive': 0, 'spans': 0,
                                           'unclosed': 0, 'credits': 2})  # the call writing the end line
        self.assertEqual(r['credits'], 3)

    def test_a_rise_just_after_the_last_line_stays_with_its_own_call(self):
        # the auditor's back-snap repro (audit-backsnap.py): the end line is at 120.000 s, the next call's rise
        # at 120.001 s and its first record at 120.003 s. The rise is nearer the end line, but it pays for the
        # call after the window, so it drops: 3 credits, not 7.
        def at(ms, rec):
            return dict(rec, timestamp=(BASE + timedelta(milliseconds=ms)).isoformat())
        ds = 'squad'
        r = json.loads(self.report({'sess_1/messages.jsonl': jsonl(
            at(-2, split(0, 1)), at(0, ksay(0, L(ds, 'start', step='p', feature='f'))),
            at(119998, split(0, 3)), at(120000, ksay(0, L(ds, 'end', step='p', feature='f'))),
            at(120001, split(0, 7)), at(120003, ksay(0, 'the next call, after the window')))}, '--json'))
        self.assertEqual(r['credits'], 3)
        self.assertEqual({s['step']: s['credits'] for s in r['spans']}, {'p': 1})


class RoleFallback(TempTree):
    def test_role_from_the_first_role_line(self):
        def sp(*fs):
            return [{'fields': f} for f in fs]
        read, ccr = sp(F('d', 'start', step='read')), sp(F('coupling-cohesion-review', 'start'))
        logs = [S.Log(0, F('d', 'start', step='read'), 0), S.Log(1, F('d', 'end', step='audit'), 0),
                S.Log(2, F('d', 'start', step='develop'), 0)]
        self.assertEqual(S.role_of(read, False, logs), 'auditor')  # start or end: the first one wins
        self.assertEqual(S.role_of(sp(F('d', 'start', step='develop')), False, logs), 'developer')  # span first
        self.assertEqual(S.role_of(read, False, logs[:1]), 'other')
        self.assertEqual(S.role_of(ccr, False, [S.Log(0, F('coupling-cohesion-review', 'start'), 0)]),
                         'structure reviewer')
        self.assertEqual(S.role_of([], False, logs), 'other')

    def test_resumed_subagent_takes_the_role_line_in_the_window(self):
        # an old audit pass before the window; resumed in the window, its first line is read and develop ends later
        ds = 'squad'
        files = {'s.jsonl': jsonl(say(20, L(ds, 'start', step='phase-3', feature='f')), *[ev(m) for m in range(21, 40)],
                                  say(40, L(ds, 'end', step='phase-3', feature='f'))),
                 's/subagents/agent-x.jsonl': jsonl(
                     say(0, L(ds, 'start', step='audit', task='A1')), ev(1), say(2, L(ds, 'end', step='audit', task='A1')),
                     say(25, L(ds, 'start', step='read', task='A2')), ev(26), say(27, L(ds, 'end', step='read', task='A2')),
                     say(28, L(ds, 'end', step='develop', task='A2')))}
        code, out, err = run('time-report', self.write(files), '--feature', 'f', '--json')
        self.assertEqual(code, 0, err)
        self.assertEqual({x['role'] for x in json.loads(out)['roles']}, {'sergeant', 'developer'})

    def test_with_no_line_in_the_window_an_older_pass_gives_no_role(self):
        # an old audit pass ends at 1; read runs from 5 to 25 over the window 10..20; develop ends at 26
        ds = 'squad'
        files = {'s.jsonl': jsonl(say(10, L(ds, 'start', step='phase-3', feature='f')), *[ev(m) for m in range(11, 20)],
                                  say(20, L(ds, 'end', step='phase-3', feature='f'))),
                 's/subagents/agent-x.jsonl': jsonl(
                     say(0, L(ds, 'start', step='audit', task='A1')), say(1, L(ds, 'end', step='audit', task='A1')),
                     say(5, L(ds, 'start', step='read', task='A2')), *[ev(m) for m in range(6, 25)],
                     say(25, L(ds, 'end', step='read', task='A2')), say(26, L(ds, 'end', step='develop', task='A2')))}
        code, out, err = run('time-report', self.write(files), '--feature', 'f', '--json')
        self.assertEqual(code, 0, err)
        self.assertEqual({x['role'] for x in json.loads(out)['roles']}, {'sergeant', 'developer'})

    def test_role_from_all_logs_when_no_line_is_in_the_window(self):
        # the subagent's only span starts before the window and ends after it, so no line is inside
        ds = 'squad'
        files = {'s.jsonl': jsonl(say(10, L(ds, 'start', step='phase-3', feature='f')), *[ev(m) for m in range(11, 20)],
                                  say(20, L(ds, 'end', step='phase-3', feature='f'))),
                 's/subagents/agent-x.jsonl': jsonl(
                     say(5, L(ds, 'start', step='read', task='A2')), *[ev(m) for m in range(6, 25)],
                     say(25, L(ds, 'end', step='read', task='A2')), say(26, L(ds, 'end', step='develop', task='A2')))}
        r = json.loads(run('time-report', self.write(files), '--feature', 'f', '--json')[1])
        self.assertEqual({x['role'] for x in r['roles']}, {'sergeant', 'developer'})


def spent(m, mid, n, model='claude-opus-5-6'):
    """An assistant record of one model call with n input tokens."""
    return {'type': 'assistant', 'timestamp': ts(m), 'message': {
        'id': mid, 'model': model, 'content': [{'type': 'text', 'text': 'work'}], 'usage': {'input_tokens': n}}}


class Now(TempTree):
    """--now and --session: a forgotten log line costs the split by step, never the total."""
    DESIGN = [say(0, L('squad', 'start', step='phase-design', feature='f')), spent(1, 'a', 1000),
              say(2, L('squad', 'end', step='phase-design', feature='f'))]
    BUILD = [spent(m, f'b{m}', 100000) for m in range(3, 13)]

    def report(self, files, *args, feature='f'):
        code, out, err = run('time-report', self.write(files), '--feature', feature, '--json', *args)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def total(self, files, *args):
        return self.report(files, *args)['tokens']['total']

    def test_work_after_the_last_line_counts_only_with_now(self):
        files = {'s.jsonl': jsonl(*self.DESIGN, *self.BUILD),
                 's/subagents/agent-x.jsonl': jsonl(spent(5, 'x', 7), spent(6, 'y', 7))}
        self.assertEqual(self.total(files), 1000)
        r = self.report(files, '--now')
        self.assertEqual((r['tokens']['total'], r['totals']['elapsed'], r['after_last_line']), (1001014, 720, 600))
        self.assertEqual([(x['skill'], x['tokens']['total']) for x in r['skills']],
                         [('squad', 1000), ('(no span)', 1000000), ('(no span)', 14)])

    def test_now_keeps_the_open_step_open(self):
        files = {'s.jsonl': jsonl(*self.DESIGN, say(2.5, L('squad', 'start', step='phase-build', feature='f')), *self.BUILD, ev(13))}
        rows = {x['step']: x['tokens']['total'] for x in self.report(files, '--now')['skills']}
        self.assertEqual(rows, {'phase-design': 1000, 'phase-build': 1000000})

    def test_now_stops_where_another_feature_starts(self):
        g = say(8, L('squad', 'start', step='phase-plan', feature='g'))
        self.assertEqual(self.total({'s.jsonl': jsonl(*self.DESIGN, *self.BUILD[:5], g, *self.BUILD[6:])}, '--now'), 501000)

    def test_now_is_not_stopped_by_other_lines(self):
        lines = [say(4.5, L('squad', 'end', step='gate-plan', feature='g')), say(4.6, L('another-skill', 'start'))]
        self.assertEqual(self.total({'s.jsonl': jsonl(*self.DESIGN, *self.BUILD[:2], *lines, *self.BUILD[2:])}, '--now'), 1001000)

    def test_now_with_the_next_feature_in_the_same_message(self):
        both = say(2, L('squad', 'end', step='phase-design', feature='f'), L('squad', 'start', step='phase-plan', feature='g'))
        self.assertEqual(self.total({'s.jsonl': jsonl(*self.DESIGN[:2], both, *self.BUILD)}, '--now'), 1000)

    def test_session_adds_work_that_moved(self):
        old = spent(-9, 'old', 5)  # before the feature began
        files = {'s.jsonl': jsonl(*self.DESIGN), 'moved.jsonl': jsonl(old, *self.BUILD), 'other.jsonl': jsonl(*self.BUILD)}
        self.assertEqual(self.total(files, '--now'), 1000)
        r = self.report(files, '--session', 'moved', '--session', 's')
        self.assertEqual((r['tokens']['total'], r['transcripts']['sessions']), (1001000, 2))

    def test_session_stops_where_another_feature_starts(self):
        g = say(8, L('squad', 'start', step='phase-plan', feature='g'))
        files = {'s.jsonl': jsonl(*self.DESIGN), 'moved.jsonl': jsonl(*self.BUILD[:5], g, *self.BUILD[6:])}
        self.assertEqual(self.total(files, '--session', 'moved'), 501000)

    def test_session_alone_when_no_line_has_the_feature(self):
        files = {'s.jsonl': jsonl(*self.BUILD)}
        self.assertEqual(run('time-report', self.write(files), '--feature', 'f', '--now')[0], 1)
        r = self.report(files, '--session', 's')
        self.assertEqual((r['tokens']['total'], r['last_line']), (1000000, None))
        out = run('time-report', self.write(files), '--feature', 'f', '--session', 's')[1]
        self.assertIn('No log line has the feature', out)

    def test_session_that_cannot_be_used_is_an_error(self):
        root = self.write({'s.jsonl': jsonl(*self.DESIGN), 'before.jsonl': jsonl(spent(-9, 'old', 5))})
        for sid, words in (('nope', 'no such session: nope'), ('before', 'has no event after')):
            code, out, err = run('time-report', root, '--feature', 'f', '--session', sid)
            self.assertEqual((code, out), (2, ''))
            self.assertIn(words, err)

    def test_session_id(self):
        self.assertEqual(S.session_id('/p/abc.jsonl'), 'abc')
        self.assertEqual(S.session_id('/p/h/sess_1/messages.jsonl'), 'sess_1')

    def test_the_note_names_the_last_line_only_after_a_long_gap(self):
        root = self.write({'s.jsonl': jsonl(*self.DESIGN, *self.BUILD)})
        out = run('time-report', root, '--feature', 'f', '--now')[1]
        self.assertIn(f"last log line is at {ts(2)[:-5]}Z", out)
        self.assertNotIn('last log line', run('time-report', root, '--feature', 'f')[1])
        self.assertNotIn('last log line', run('time-report', root, '--feature', 'f', '--now', '--idle', '10')[1])

    def test_usage_line(self):
        def line(total=0, cost=0.0, unpriced=0, work=600, **kw):
            return S.usage({'tokens': dict(S.tokens(), total=total, cost=cost, unpriced=unpriced), 'totals': {'working': work}, **kw})
        self.assertEqual(line(15900000, 16.64, work=2538), 'Usage: 15.9M tokens, about $17, 42 minutes of work')
        self.assertEqual(line(99999, 0.5, work=5400), 'Usage: 99999 tokens, about $0.50, 1.5 hours of work')
        self.assertEqual(line(200000, 1.0, 5), 'Usage: 0.2M tokens, about $1.00 plus tokens with no known price, 10 minutes of work')
        self.assertEqual(line(200000, 0.0, 200000), 'Usage: 0.2M tokens (no price known), 10 minutes of work')
        self.assertEqual(line(), 'Usage: no token data, 10 minutes of work')
        self.assertEqual(line(cost=12.34, kiro=True), 'Usage: 12.3 credits, 10 minutes of work')
        self.assertEqual(line(kiro=True), 'Usage: no credit data, 10 minutes of work')
        out = run('time-report', self.write({'s.jsonl': jsonl(*self.DESIGN)}), '--feature', 'f')[1]
        self.assertEqual(out.splitlines()[2], 'Usage: 1000 tokens, about $0.00, 2 minutes of work')


class Shares(unittest.TestCase):
    def test_pct(self):
        self.assertEqual([S.pct(p, w) for p, w in ((1, 4), (2, 3), (0, 5), (1, 1000), (5, 1000), (10, 1000), (1, 0), (0, 0))],
                         ['25%', '67%', '0%', '<1%', '<1%', '1%', '-', '-'])


if __name__ == '__main__':
    unittest.main()
