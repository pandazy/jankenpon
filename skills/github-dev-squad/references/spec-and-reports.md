# Spec files and HTML reports

Everything lives in `<spec root>/<feature>/` (SKILL.md, rule 7).

```
plan.md                         short path only
requirements.md  design.md  tasks.md  pr-description.md
report-requirements.html  report-design.html  report-cleanup.html    full path only
report-final.html               every path
evidence/<task_id>/...          every path (a change with one task: evidence/1/)
evidence/structure-review.md    when it ran
```

## plan.md (short path)

What changes and what does not, how, the files, how it will be tested, and the questions with the commander's answers.

## requirements.md

```markdown
# Requirements: <feature>

**Repository:** owner/name (public | private). **Base:** main. **Branch:** name. **Issue:** #123 or none
**Code:** new | existing. **Mode:** fast | thorough, and why. **ASVS check:** none | level N (only when offered)

What the change is and why, in 2–4 sentences.

### R1: <short name>
As a <role>, I want <capability>, so that <benefit>.
1. R1.1: WHEN <event> THE SYSTEM SHALL <response>.
2. R1.2: IF <problem> THEN THE SYSTEM SHALL <response>.

## Out of scope
## Open questions
- Question. Recommended answer.
```

One testable response per criterion.

## design.md

Overview; project facts (commands, coverage threshold, e2e tool, CI checks, conventions, scale and targets or your assumption); components, data flow and a diagram; error handling; what each kind of test proves; risks; and an evidence table (claim, grade, source) for what the design rests on.

## tasks.md

```markdown
# Tasks: <feature>

## Group 1: <milestone>
- [ ] 1.1 <task>. R1.1, R1.2. Files: a.ts, a.test.ts. After: none
- [ ] 1.2 <task>. R2.1. Files: b.ts. After: 1.1

## Waves
| Wave | Tasks or groups | Why they don't conflict |
|---|---|---|

## Decisions
| What | Who decided | Decision and reason | Result |
|---|---|---|---|
```

"Decisions" holds the gate answers, what was agreed for each review comment, serious problems beyond the change, and what the sergeant decided alone.

## HTML reports

One self-contained file per gate: inline CSS, diagrams as inline SVG, nothing loaded from the network. Write with `/crystal-clear`. In this order:

1. **Header:** feature, gate, date.
2. **The answer** in 2–4 sentences.
3. **Decisions for the commander,** numbered, each with a recommendation.
4. **The detail:**
   - *Requirements:* the criteria, out of scope, open questions.
   - *Design:* the diagram, the components, the evidence and risks, the task table and waves, and any requirement that no task covers, in red.
   - *Clean-up:* the items for the commander (where, why it matters, cost of the fix, effect on speed and behaviour, recommendation), then one line each for what the sergeant decided. If an ASVS check ran: its verdict counts, what failed, and what is not verified. No code quotes, secrets, host names or business names from it.
   - *Final:* the parts below.

**The final report** is written on every path. A quick change fits on one short page: leave out a part that has nothing to say, except "For next time". In this order:

1. What was asked, and what was built.
2. What was run, with the real results, and the path of each evidence file. For a visual change, show the before and after pictures here, scaled down and inside the file.
3. What the audits and the structure review found, in which round, and what was done about it. If one did not run, why.
4. The decisions made on the commander's behalf.
5. **For next time:** up to three things that would have saved time or found a problem earlier. For each, what happened and what to do instead. Name the file or module, because later work searches for it. If there is nothing, write "Nothing new".
6. **Time spent.** On the quick path the usage line is enough.

**Time spent** comes from the run of `scripts/time-report.py` for the usage line: total time, tokens and estimated cost; the top five skills and steps; the "Per role" table; the waits at gates. Say that the cost is an estimate from list prices. Keep the script's own notes, such as `*` for tokens without a price. A Kiro run shows credits instead. The current phase shows as unclosed, which is expected. If some work is not counted, show the numbers anyway and say what they cover. If the script fails, show its message.

Use a readable width (about 960px), the system font, a light background and good contrast. Colour carries meaning only, always with a text label. Split a diagram with more than about 12 boxes. Choose and check charts with `/chart-craft`.
