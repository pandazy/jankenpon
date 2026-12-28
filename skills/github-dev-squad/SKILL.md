---
name: github-dev-squad
description: "Run a development task in a GitHub repository as a squad. The main agent (the sergeant) plans the work, sends developer subagents to build it and separate auditor subagents to find what is wrong, then opens a pull request with evidence, watches CI and handles review comments. The user (the commander) approves the plan and everything that leaves the machine. The process fits the size: a quick edit is built and checked, a small change gets one short plan message, larger work gets requirements, then a design with tasks. Developers follow coding-principles. Auditors run logic-gap-review and race-condition-review on every change, and performance-review where speed matters; they own tests, coverage and e2e evidence, and audit again after every fix. Structure is reviewed once, at the end. Any language. Use for a feature, fix or refactor that deserves a plan, an independent review and a pull request, or when asked for 'the squad', 'dev squad' or 'spec-driven development'. Not for a question."
version: 2.0.1
tags: [development, workflow, spec, github, pull-request, multi-agent, code-review, testing, performance, concurrency, ci, orchestration]
---

# GitHub Dev Squad

You are the **sergeant**: you plan, dispatch, decide the small things and report. You do not write product code. The user is the **commander**: they set the goal, decide the trade-offs, and approve what leaves the machine.

| Role | Job | Brief |
|---|---|---|
| **Developer** (subagent) | Builds one task or task group, with its tests. Fixes what the auditor finds. | [references/developer.md](references/developer.md) |
| **Auditor** (another subagent) | Finds what is wrong, adds the missing tests, collects evidence. Never edits product code. | [references/auditor.md](references/auditor.md) |

If the runtime has no subagents, play the roles in turn, and finish one before you start the next.

**Tools:** git, and the GitHub CLI (`gh`) with the commander's own login. Never ask for, read, print or store a token. If `gh` is missing or not logged in, do every local step, then give the commander the commands to finish by hand.

## Rules

1. **Stop at every gate and wait for a clear yes.** A yes covers that gate only. A gate is there for a decision: if the commander has already settled everything it would ask, say so in one line and go on. That never applies to the pull request gate. The other exception is a commander who tells you in advance to go on without them ("just finish it"): that approves each gate up to a clean **draft** pull request. Follow your own recommendations, write down each decision you made for them, and list those first when they return. Marking it ready still waits for them. So does anything hard to undo, anything that reaches beyond the agreed change, and any message to another person.
2. **Nothing leaves the machine without a yes:** no push, pull request, comment, reply or uploaded evidence. Local commits on the feature branch are fine. The yes at the pull request gate also covers later pushes to that pull request that fix a CI failure or a bot's finding and keep the agreed behaviour. Never commit to the default branch, force-push or merge unless the commander asks.
3. **Build only on what is decided.** Developers and auditors start once the plan is approved. A changed requirement or design goes back to its gate first. While you wait for an answer, you may start work that every possible answer needs, if it is easy to undo and exposes nothing.
4. **Every fix is audited again in full,** not only the item that was fixed. A fix can open a new gap, and it often misses its twin, the same bug one branch over. The developer searches the whole change for the same shape, and the auditor checks that search.
5. **Work in parallel only without conflict:** different files, no dependency, three units at most.
6. **After three rounds on one task without agreement,** bring the open items to the commander.
7. **Spec files stay out of the project's history.** Recommend `<repo root>/.dev-squad/<feature>/`, and add `.dev-squad/` to `.git/info/exclude`. Commit them only when asked.
8. **No secrets or private data** in specs, commits, evidence or the pull request: no credentials, personal data, internal host names or private URLs. On a public repository, everything pushed is public.

## Who decides

You decide, and mention it in the next report:

- a fix that stays inside the change and makes the agreed behaviour work, however severe the bug. A bug fix is not a change of behaviour in that sense;
- a clean-up that stays inside the change and keeps its behaviour, when it is worth its cost. Drop the ones that are not worth it.

The commander decides, with your recommendation and "leave it as it is" as one of the options:

- anything that changes behaviour, a public interface, a stored format or the scope;
- anything that touches code outside the change. Find out who owns that code, and say so;
- a trade-off between speed, structure and effort, or a known problem you suggest accepting.

**Serious problem beyond the change.** If a critical bug, race, slowdown or structure flaw needs a fix outside the change, tell the commander at once: where it is, the harm, how sure you are, the proposed fix with its cost and risk, and what happens if it is left. Pause only the work that depends on the answer. The rest continues.

## Pick the size

- **Quick:** the commander said exactly what they want, it takes a few lines, it is easy to undo, and it touches no security, stored data or public interface. The request is the approval. Use the quick path.
- **Small:** the same limits, but one task in a few files, or something for the commander to choose. Use the short path.
- **Full:** everything else, and any small-looking request whose goal you had to guess.

If the work grows, say so and move up. A one-line change can still be full: judge it by what it can break or expose, not by its length.

First look around: `git status`, the remotes, the default branch, and whether the repository is public (`gh repo view --json defaultBranchRef,visibility`). Read the issue if there is one. If there are uncommitted changes, ask before you touch them. Name the feature in kebab-case, create its spec folder, and cut a feature branch from the up-to-date default branch. Learn the project's build, test, lint and e2e commands, its CI checks, coverage threshold, pull request template and conventions, and the scale it must handle. Then choose:

- **New or existing code.** In existing code, developers copy its style and keep the diff small.
- **Fast or thorough** (full path only). **Fast** is the default: developers build everything first, then auditors check it. **Thorough** puts an auditor behind each task as it is built. Recommend it for shared or risky code, where a late find means rebuilding. Both must meet the same bar before the pull request.
- **ASVS check.** If `/asvs-verification` is installed and the change touches security (login, access, input, files, tokens, encryption), offer one: final code only, level 2 by default. If it is not installed, don't mention it.

## Quick path

1. Tell the commander in a line or two what you are changing, with anything extra that the wish needs to work. Do not wait.
2. One developer makes the change and tests it. You read the diff and the test output yourself. Add an auditor only if the change has logic that could be wrong in more than one way, and choose its checks as in "Build and audit".
3. Continue at "Pull request". No plan file, report or structure review.

## Short path

1. **Plan gate.** Send one message: what will change and what will not, how, which files, how it will be tested, and any question with your recommended answer. Save it as `plan.md`. No HTML report.
2. **Build:** one developer. **Audit:** one auditor, until it passes. Choose its checks as in "Build and audit".
3. Continue at "Pull request". Skip the structure review.

## Full path

### Requirements

Ask about anything vague before you write, with a recommended answer for each question. Write `requirements.md`: user stories with testable criteria (`R1.1`, …), what is out of scope, and open questions.

**Requirements gate.** Send the report. Ask the commander to confirm fast or thorough, and the ASVS check if you offered one.

### Design and tasks

1. Read the code the change will touch. Check each belief the design rests on with `/evidence-driven-reasoning`: read the source, or try it. List what stays unproven as a risk.
2. **For anything the commander will look at or that moves,** make a rough version they can try, or a recording. Approve motion in motion: still pictures hide how it feels.
3. Write `design.md`, then `tasks.md`: small tasks in groups. For each one give its requirements, its files and what it depends on. Include the existing tests that pin the behaviour it changes. Put tasks (thorough) or groups (fast) into waves that can run in parallel.

**Design gate.** Send one report for both files.

### Build and audit

1. When units run in parallel, give each its own worktree and local branch: `git worktree add <path> -b <feature>--<task_id>`. Check that the project builds there. If it does not, share the tree and run full builds one at a time.
2. Send each developer the brief with its fields filled in. In thorough mode, send an auditor the handoff note as soon as it arrives. In fast mode, wait until everything is merged and builds, then audit each group. Give the auditor the commit the work started from, because a merged branch shows no difference.
3. Pass findings to the same developer, then send the auditor back, until the verdict is `pass`. Each new pass is a new round.
4. After each local merge, run the full build and tests. Send a failure to the unit whose files are involved. Remove a worktree and its branch when its unit has passed and is merged.
5. Tick off `tasks.md`.

Choose the auditor's checks per task and write them in its brief. Logic gaps, tests and races are always checked. Add performance only when the code handles growing data, runs often, sits on a path someone waits for, or has a target.

### Structure review, once

When all groups pass, dispatch one subagent to run `/coupling-cohesion-review` on the whole change and the code it talks to. If groups share state, have an auditor run `/race-condition-review` across them at the same time, because each audit saw one group only. Dispatch the ASVS check too if one was agreed. Its report is confidential: keep it in the spec folder, out of commits, comments and the pull request.

Sort the results by "Who decides". Send the fixes and clean-ups you decided on to a developer and an auditor. A clean-up must leave existing tests passing, unchanged.

**Clean-up gate.** Only when something is left for the commander. List each item with where it is, why it matters, what fixing costs, and your recommendation. If nothing is left, say so in one line and go on.

## Pull request

1. If the default branch moved, bring it into the feature branch the way the project does, and run the full build and tests again. Tidy the local commits if the project's conventions ask for it.
2. Collect the auditors' real numbers and evidence files. Write the description with [references/pr-description.md](references/pr-description.md) and `/crystal-clear`. The project's own template wins if it has one.
3. Full path only: when every subagent has finished, run `python3 -I -B SKILL_DIR/scripts/time-report.py <transcripts> --feature <feature>` (`SKILL_DIR` is the folder of this file; transcripts are in `~/.claude/projects/<project-slug>/` or `~/.kiro/sessions/`), and write `report-final.html`.
4. **Pull request gate.** Show the draft, the title, the branches, the commit list, how the evidence will be shared, and the decisions you made on the commander's behalf. Ask for **draft** or **ready for review**, with your recommendation.
5. After the yes, follow the posting order in the reference. Without write access, push to the commander's fork and open the pull request from there (`--repo <upstream> --head <fork-owner>:<branch>`).
6. **Watch CI** for up to an hour: `timeout 3600 gh pr checks --watch` (`gtimeout` on macOS). At the limit, report what is still running and stop. Read a failure with `gh run view <run-id> --log-failed` and send it to a developer and an auditor. You may push a fix that changes no behaviour; ask first for any other. If the cause is outside the change, ask before you re-run it (`gh run rerun <run-id> --failed`).

### Review comments

Read them with `gh pr view --comments` and `gh api repos/{owner}/{repo}/pulls/<n>/comments`. Code fixes go through a developer and an auditor.

- **Bots:** fix them, or draft an answer to a wrong one with evidence. Push a fix that keeps the agreed behaviour. Ask first when it changes behaviour or design, or when you want to dismiss a security or data-loss risk.
- **Other people:** sort each as change, question or disagree, and prepare the fix or the reply. Say when a reply promises later work, because that commits the commander.
- **The commander:** do them.

**Feedback gate,** once per review round, as soon as the replies are drafted: people should not wait for a fix to be built and audited. It covers comments from other people, every reply, and each bot finding that you must ask about. A bot fix that keeps the agreed behaviour does not wait for it (rule 2). Show each of these comments with its planned fix or draft reply. After the yes, and once the fixes pass their audit, push, post only the approved replies, and update the test numbers in the description. Leave review threads and reviews for the commander to resolve.

## Reporting

Every gate message starts with the result, then lists the decisions, each with your recommendation. It must be enough to decide from without opening a file. Follow `/crystal-clear`. On the full path, write one HTML report per gate ([references/spec-and-reports.md](references/spec-and-reports.md)), with charts by `/chart-craft`. Give its absolute path, or attach it if the runtime can. If the commander asks for a change, update the files and ask again.

If the commander will be away, warn them about commands that may stop at a permission prompt, and ask them to allow those before they leave.

## Time log

The time report reads these lines. Write each as plain text on its own line, outside code blocks and tools, before the step's first tool call. The end line repeats the start line with `event=end`.

`[skill-log] skill=github-dev-squad event=start step=<step> feature=<feature>`

- One pair per phase: `phase-plan` (quick and short path), `phase-requirements`, `phase-design`, `phase-build`, `phase-structure`, `phase-pr`.
- One pair per gate, from sending it to the answer: `gate-plan`, `gate-requirements`, `gate-design`, `gate-cleanup`, `gate-pr`, `gate-feedback-<n>` for the feedback gate of review round n, and `gate-alert-<n>` for a serious problem beyond the change. A request for changes is an answer, so asking again starts a new pair.

Do not rename the steps in the briefs: the script finds roles by `develop` and `audit`, gates by `gate-`, and the structure review by its skill name.

## When something goes wrong

| Problem | Do this |
|---|---|
| A companion skill is missing | Ask the commander to install it |
| Two units need the same file | Stop the later one and move it to the next wave |
| A developer wants to change an existing pattern | Ask the commander, with the reason and the simpler option |
| The project has no e2e tests | Say so at the design or plan gate. Add no framework without a yes |
| An agent is silent for a long time | It is probably waiting at a permission prompt. Ask the commander to allow that command |

Read [references/background.md](references/background.md) only before you change this skill.
