---
name: skill-craft
description: "Create a skill that is proven to help, or find out early that it should not be built. Starts from a real failure, watches what an agent does without the skill, then researches authoritative sources three ways: to strengthen the idea, to debunk it, and to find a deeper way to solve the problem. Keeps only the findings that change what the agent does, writes a small skill, and compares fresh runs with and without it: are the results better, and does the agent keep to the wanted flow? Use when asked to create, design or research a new skill, turn a workflow, lesson or conversation into a skill, substantially rework an existing one, fix a skill that does not start when it should, or check whether a skill really helps, even if the user only says 'let's make a skill for X'. Not for small wording edits to a skill."
version: 1.4.0
tags: [skill, authoring, research, evaluation, meta]
---

# Skill Craft

A skill can earn its place in two ways:

- **Better results:** the agent finds, builds or decides something better with it than without it.
- **A steady flow:** the agent works the way the user wants, every time, and the user does not have to type it again. This covers the order of the steps, the limits, the points where it stops for approval, and the shape of the report.

One of the two is enough, so judge them apart. Good sources and good writing prove neither: a well-researched skill can still change nothing, or make results worse. So look at the failure first, research second, write third, and compare at the end.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=skill-craft event=start` before step 1, and `[skill-log] skill=skill-craft event=end` when you finish or stop early. If the caller gave you a task id, add `task=<id>` to both.

## Pick the path

- **Full path (steps 1–7):** the skill teaches judgment or a method.
- **Light path (steps 1, 2, 5, 6, 7):** the skill records a known procedure, such as a command sequence or a team convention. The source is the procedure itself, so follow it instead of researching it. Skip the premise and every other research item.
- **Rework, or a check of an existing skill:** in step 1, skip the "existing skill" row. Compare with the current version as well as with no skill. Before the first edit, copy the whole skill folder to the work folder (step 2), and tell the user where the copy is. For a check only, do steps 1, 2 and 6 and report. Before you change the skill, make the stop in step 4, on the light path too.

## Step 1: Frame the problem

Look in the conversation, past sessions, the user's corrections and the existing skills before you ask the user anything. Write down:

- **The failure:** what goes wrong today, with a real example. The user's own corrections are the best source, because no public document has them.
- **The result:** what a good output looks like, and who judges it.
- **The flow:** the steps, limits, approvals and report shape that the user would otherwise type each time. Write "none" if there are none.
- **The boundary:** what the skill does not cover.
- **The runner:** which model or agent will run the skill. A smaller model may need help that a stronger one does not.
- **The premise:** the belief the request rests on ("re-reading an answer makes it more accurate"). Step 3 tests it.
- **The principles (existing skill only):** what the skill is for, its hard rules, the decisions its owner already made, and what other skills or callers need from it. Look in its background notes, its history and the skills that call it.
- **The harness (existing skill only):** the structure that organizes the work, apart from what the skill teaches: the phases and their order, the paths for different sizes, the roles and handovers, the approvals, the checks before the next step, and every file, report, record or log line it leaves behind. List each part with its purpose and who relies on it: the owner, a later run, a script or another skill. If you can't find the purpose of a part, ask the owner. Don't call it useless: a report that no agent reads may be how the owner sees that the work is done, or how later work learns.

Then check that a skill is the right tool:

| The need | Better answer than a new skill |
|---|---|
| Applies to every session or every reply | A line in the always-loaded instructions |
| Must happen every time, with no exceptions | A hook or an automated check |
| Has one correct output for each input | A script |
| Is mostly covered by an existing skill | Extend that skill |
| Will happen once | Just do the task |

If a row fits, **stop and tell the user before you build anything.**

## Step 2: Watch an agent without the skill

Write two or three realistic requests, in the words the user would type. Include one hard or unusual case. Save them, because step 6 uses them again.

Make one work folder for everything you save. Put it in the project, outside the skill's folder, and not in a temporary folder, because the user may open it later. Save every output there word for word: one folder per version (`none`, `old`, `new`), and the same file name for the same request.

Give each request to a fresh subagent that has not seen this conversation, on the model that will run the skill. Start it with your own subagent tool, not as a separate `claude -p` session, which costs more. Do not mention the skill or what you hope to see. **If a request would change anything real** (a deployment, a certificate, a published review), use a safe copy, or ask for the plan and the commands only. If a stand-in replaces a real tool, first check inside a test session which of the two runs: the shell's startup files can put the real one first. The same goes for step 6. If a request has an expected result, check that result yourself first, and state every fact it depends on.

Read the full outputs and list what went wrong and **what was already right**. If step 1 names a flow, also list which parts of it the agent skipped.

- **The results are fine, but the agent skipped parts of the flow:** that is reason enough for a skill. Take the light path and write down the flow only.
- **Nothing important went wrong, and no part of a flow was skipped:** do a short search for what experts in the field expect, and check the outputs against it, because weak work can look fine to a non-expert. If they still hold up, stop. Tell the user what you ran, and ask for a real case that went badly.
- **The user has a real failure that your runs did not show:** the real failure wins. Run its original material before you decide.
- **The agent lacks an ability** (for example, visual taste), not knowledge: instructions rarely fix that. Tell the user before you go on.
- **Specific mistakes:** these are what the skill must fix.

## Step 3: Research in three directions

Follow `/evidence-driven-reasoning` for evidence grades. For a wide topic, run one research pass per subtopic in parallel.

1. **Strengthen:** what do standards, studies, official documents and recognized practitioners say about these mistakes?
2. **Debunk:** search for evidence *against* the premise and against popular advice in the field. Look for failed replications, "considered harmful" arguments, and conditions where the advice stops working.
3. **Deepen:** how do experts frame this problem? Is there a cause under the stated one, or a neighboring field that already solved it?

For each source, record whether you **read it in full**, **read part of it** or **recalled it from memory**. A recalled source is a lead: it never supports a number or a **must** rule. When sources disagree, record both sides and choose for the user's case.

**If the evidence goes against the premise, stop.** Tell the user what you found, how strong it is, and what you would build instead. Do not quietly build a corrected version.

## Step 4: Keep the essentials

Ask of each finding: *which mistake from step 2 does it prevent, or which likely mistake that those runs could not show?* If you keep one for a mistake the runs could not show, add a test request that would show it. Then give each finding one place:

| The finding | Where it goes |
|---|---|
| Prevents a mistake, and needs judgment | A rule in `SKILL.md`, with its reason |
| Prevents a mistake, and a machine can check it | A script, with tests |
| Needed only in some cases | A file in `references/`, with a line that says when to read it |
| Explains why the skill is built this way | `references/background.md` |
| Part of the flow the user wants | One short line in `SKILL.md`, even if the agent often does it unasked |
| Anything else that the agent already does, or that changes nothing | Drop it |

Expect to drop most of what you found. A finding is not a rule because it was hard to find or comes from a famous source.

Tell the user in a few lines: what the research changed, the essentials you kept, the notable ones you dropped, and any choice that is theirs. For a new skill, continue unless a choice blocks you.

**Before you change an existing skill, stop and show the plan:** what stays, what changes, what goes, and why. List every principle it touches, with what would be lost. Discuss it, and wait for a yes. "Make it shorter" is not a yes to dropping a principle. If a test changes the plan later, ask again. Checks, drafts outside the skill's folder and wording fixes that change no rule need no yes; mention the fixes afterwards.

**If the plan changes the harness, show that part separately.** Go through the list from step 1, for each path of the new version, and compare old and new: what is gained, what is lost, and who relied on it. A part that only one path loses is a loss too, such as a report that small tasks no longer get. Ask the owner to confirm each loss by its name. A yes to "shorter", or to a plan that did not name the loss, does not cover it. If no part of the harness changes, say so in one line.

## Step 5: Write it small

- **Teach the method, not the example.** Use your real case to find the rule, then state the rule for any case.
- **Say what to do and why.** Give one default, not a menu. Give exact steps only where a mistake is costly.
- **Give a way out.** State when a heavy step can be skipped, and what to do when a tool or source is missing.
- **Stay small.** `SKILL.md` has a ceiling of 500 lines or about 5,000 tokens, and shorter is better. If it covers two jobs, make two skills.
- **Description:** what it does, when to use it in the user's own words, and the nearest case where it should not run. At most 1,024 characters.
- **Fit the collection:** follow the target repository's layout, naming and build. Name companion skills instead of repeating them.
- **Keep it clean:** no secrets, personal data, internal names or copied text. For a skill that may be shared, search the files for internal terms.

Then read the whole skill for contradictions, repetition and terms that change meaning. Repeat until a pass finds nothing that would change what the agent does, three passes at most. For an existing skill, compare the new text with the list of principles: each one is still there, or the user agreed that it goes.

## Step 6: Prove it

1. Run the step 2 requests again with fresh agents. Give them the path to the skill file, and keep everything else the same: model, tools and wording.
2. Compare each pair. For outputs that need judgment, ask a fresh agent to compare them **without knowing which one had the skill**. Read the outputs yourself too.
3. If step 1 names a flow, check each part of it in every run: did the agent do it? Look at what it did, not only at what it reported.
4. If the harness changed, or the skill is a process, compare the old and the new version from start to finish, on every path that changed: let agents do a small real task in a safe copy. Look at what each run leaves behind, not only at its answer: which approvals it asked for, which files, evidence and records exist at the end, and whether a later run could go on from them. A judge who reads only the answers can't see that a report is missing. Put the result in a table of gains and losses.
5. Compare the cost: time, tokens, extra steps, and the length of the output. A skill often makes output longer without making it better.
6. If the description is new or changed, check in real sessions that the skill starts. Six to eight requests are enough: about half should start it, the others are near misses that should not. Run them once, and again only after you change the description:

   ```
   python3 <this skill>/scripts/start_check.py --skill <draft> --requests <file> --model <runner> --with <similar skills>
   ```

   `--help` explains the rest. It uses Claude Code. For another runner, or if the check fails, let a fresh agent choose from a list of descriptions, and report that the start was not tested in a real session.
7. If the user can judge the outputs, build a page in the work folder that shows the versions side by side, with `scripts/side_by_side.py`. The user may see what you and the blind comparison missed.

| Result | Do this |
|---|---|
| Clearly better results, at an acceptable cost | Keep it |
| Same results, but the agent follows the flow more often | Keep the flow, and cut the rest that changed nothing |
| Same results and same flow | Cut the parts that changed nothing. If nothing is left, suggest dropping the skill. The user decides |
| Worse results, or a higher cost with no gain in results or flow | Find the rule that caused it, then fix or remove it |
| Shorter or faster, but a part of the harness is gone that the owner did not give up | Put it back, or ask |

After any change to the rules, repeat the requests that the change can affect, or list the change as untested. Stop after three rounds without progress and report that. Two or three pairs show large effects only, so never report them as a measured improvement rate.

If you cannot run fresh agents, say **"not tested"** in the first lines of your report and give the user the requests to try. Trying the skill yourself does not count: you know what it is meant to do.

## Step 7: Record and hand over

Write `references/background.md` for whoever changes the skill next: how it started, the sources with their read status and what each one gave, what you rejected and why, the test results, and what is still open. The light path needs only the origin and the test results.

Tell the user, in this order: whether the results got better and how you know, whether the flow was followed and what the skill saves them from typing, what the research changed about their idea, what a changed harness gains and loses, what is still unproven, and what they need to decide. Add the path of the side-by-side page and of the old copy, if there are any. Install, commit or publish only when they ask.

Never report only "no better than no skill": it says nothing about the flow, and a reader may take it as "useless". Say also that a skill is a request, not a lock. An agent can skip a step, so a rule that must never be broken needs a hook or a permission rule.

After release, treat each correction from the user as a new test request. Fix the rule that failed instead of adding an exception.
