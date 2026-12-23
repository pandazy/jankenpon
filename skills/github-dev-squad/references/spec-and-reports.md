# Spec files and HTML reports

All files live under the spec root the commander chose in Phase 0, outside the project's history (rule 6). The layout is a plain spec-driven one: requirements, then design, then tasks.

```
<spec root>/<feature>/
├── requirements.md
├── design.md
├── tasks.md
├── report-requirements.html
├── report-design.html
├── report-tasks.html
├── report-refactor-<group>.html
├── report-final.html
├── pr-description.md
└── evidence/<task_id>/...
```

## requirements.md

```markdown
# Requirements — <feature>

**Repository:** owner/name (public | private) — **Base:** main — **Branch:** <feature> — **Issue:** #123 or none

## Introduction
What the change is and why, in 2–4 sentences.

**Site type:** new house | old house — one-line reason.
**Mode:** thorough | fast prototype — one-line reason.
**ASVS check:** none | level N, final pass | level N, each group and final pass — one-line reason. (Only when `asvs-verification` is installed.)

## Requirements

### R1 — <short name>
**User story:** As a <role>, I want <capability>, so that <benefit>.

**Acceptance criteria**
1. R1.1 — WHEN <event> THE SYSTEM SHALL <response>.
2. R1.2 — IF <condition> THEN THE SYSTEM SHALL <response>.
3. R1.3 — WHILE <state> THE SYSTEM SHALL <response>.

## Out of scope
- …

## Open questions
- Question — recommended answer.
```

EARS patterns: `WHEN` (event), `IF … THEN` (unwanted case), `WHILE` (state), `WHERE` (optional feature), or a plain `THE SYSTEM SHALL` (always true). One response per criterion.

## design.md

```markdown
# Design — <feature>

## Overview
## Project facts
Build, lint, test, e2e commands; coverage threshold; e2e tool; CI checks on pull requests; pull request template; commit and branch conventions; expected scale and performance targets (or the assumption made); conventions that matter.
## Architecture
Components, data flow, diagram.
## Components and interfaces
## Error handling
## Testing strategy
Unit / integration / e2e; which requirement each layer proves.
## Risks
Each with its evidence grade.
## Evidence
| Claim | Grade | Source |
|---|---|---|
```

## tasks.md

```markdown
# Tasks — <feature>

## Group 1 — <milestone>
- [ ] 1.1 <task> — _R1.1, R1.2_ — files: a.ts, a.test.ts — after: —
- [ ] 1.2 <task> — _R2.1_ — files: b.ts — after: 1.1

## Parallel plan
(In fast mode, the Tasks column lists task groups.)

| Wave | Tasks | Why they don't conflict |
|---|---|---|
| 1 | 1.1, 2.1 | different files, no dependency |

## Critical alerts
| # | Phase / task | Kind (performance / race / coupling / cohesion) | Where | Issue | Decision (approved / declined, and why) | Result |
|---|---|---|---|---|---|---|

## Review rounds
| Round | Comment (link) | Sort (change / question / disagree) | Action | Result |
|---|---|---|---|---|

## Gate times
| Gate | Sent (UTC) | Answered (UTC) |
|---|---|---|
| G1 | 2026-01-05T09:12:00Z | 2026-01-05T09:40:00Z |
```

Copy the "Gate times" rows from the script's gate table, as printed. When and how: see "Time log" in `SKILL.md`.

## HTML reports

One report per phase. Each report is **one self-contained `.html` file**: inline CSS, diagrams as inline SVG, no external scripts, fonts or CDNs. It must open offline in any browser.

### Content

Write the text with `/crystal-clear`. Each report has these parts, in order:

1. **Header** — feature, phase, date, status (`awaiting review`).
2. **The answer** — 2–4 sentences: what this phase decided or found.
3. **Decisions for the commander** — numbered, each with a recommendation. This is the part the commander must act on, so it comes before the detail.
4. **Body** — by phase:
   - *Requirements:* a requirement table (ID, criterion, priority), out of scope, open questions.
   - *Design:* the architecture diagram, components, an evidence table with colored grade badges, and risks.
   - *Tasks:* a task table (ID, task, requirements, files, depends on), the waves as columns, and a dependency diagram.
   - *Refactor:* a table of findings (🔴/🟡/🟢 with score, where, why it hurts, fix — as changed by the performance check, performance effect, behaviour effect, performance verdict) and a checkbox column the commander can use when replying. Leave out items already fixed as contained. Below it, a **Rejected suggestions** table (suggestion, the critical performance flaw it would cause, reason, evidence) with no checkbox, then the critical alerts raised in this phase and their decisions. Last, a **Race conditions** table with every race found for the group (from its task audits and the performance check), highest severity first: severity, where, interleaving and broken invariant, evidence, fix, and a checkbox column. When an ASVS check ran, add an **ASVS** section after it: the result line and the verdict counts, then one row per fail (requirement, where, fix, status: fixed or for approval, and a checkbox column for the ones for approval) and one row per not-verified item (requirement, why not, the check that would settle it). Follow the `asvs-verification` report rules: no code quotes, secrets, host names or business names. The skill's full report stays in the spec root.
   - *Final (G5):* a short **Time spent** section from the output of `scripts/time-report.py`: the totals, with the token total and the estimated cost; the top five skills and steps by time, and the top five by tokens; a **By role** table copied from the script's Per role table (Role, Agents, Working, % time, Tokens, Est. cost, % cost; for Kiro, Credits and % credits); the gate waits; and a note on any unclosed spans (for the open `phase-6` span, see "Time log" in `SKILL.md`). Say that the cost is an estimate from list prices, and that the real bill depends on the platform. The skills-and-steps table also has `(no span)` rows (one per role that has such calls, Time `-`) for calls made while no span was open: rank them with the others, and label them as calls outside any span. Keep a `*` on a cost (part of that row's tokens have no price), and keep the script's note on unpriced tokens. For a Kiro run, the report has credits in place of tokens and estimated cost: give the credit total, the top five skills and steps by credits (sort the table by credits; the script sorts it by time), and the By role table with its credits. Leave out the list-price, `*` and unpriced-token notes. Rank the `(auxiliary)` row with the skills and steps; it is not a role. Keep the script's credits note whole, with any check sentences it adds. If the script exits non-zero, put its message here instead of figures.
5. **Traceability** (design and tasks) — requirement → design section → task. Show a gap in red.

### Style

- Readable width (about 960px), system font stack, light background, good contrast.
- Color only to carry meaning: green = ok/measured/reproduced/strong/low, amber = weak/yellow/medium, red = gap/guess/red/high/critical. Always pair color with a text label.
- Diagrams: simple boxes and arrows in SVG. Keep labels short. If a diagram needs more than about 12 boxes, split it.
- Charts: choose and draw each chart by `/chart-craft`, and check each chart in an HTML report with its `scripts/check_chart.py`.

### Delivery

Give the commander the absolute path, and a chat summary that holds the answer and the decisions. A commander who doesn't open the file must still be able to decide from the summary alone.
