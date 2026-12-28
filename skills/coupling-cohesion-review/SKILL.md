---
name: coupling-cohesion-review
description: "Review how code is put together: what is tangled (coupling), what is scattered or in the wrong place (cohesion), and what has more structure than it needs. Works on a whole repo, a package or a change, in any language. Looks hardest where reviews usually stop too early (one rule kept in two places, facts spread over many files, hidden call orders and text formats, state with two owners, rules in the wiring, layers that carry nothing). Every finding names the wrong behaviour it already causes or the next change it makes harder, and gets the cheapest fix that removes the cause. Says what to fix first, what can wait and what to leave alone. Read-only. Optional stdlib Python scripts list signals in a large code base and check a report file. Use to assess design quality, modularity, coupling, cohesion, architecture health, dependency tangles or refactoring targets, for a last structure check of a change, or to answer 'is this over-engineered?'. Not for hunting bugs, races or slow code."
version: 3.1.1
tags: [architecture, design, coupling, cohesion, modularity, refactoring, code-review, dependencies, kiss, occams-razor, over-engineering]
---

# Coupling and Cohesion Review

Tell the owner which parts of the code will make the next changes slow or risky, and what is the least they can do about it. You return a report. Someone else changes the code.

The plain cases need no method: a file that does everything, an import cycle, an unused interface. Report all of them. Step 2 is for the ones that reviews miss, and it comes on top.

## Rules

1. **Read-only.** Never edit the reviewed code. Try things in a scratch folder outside it.
2. **No harm, no finding.** Each finding names the wrong behaviour it causes today, or a realistic next change and what goes wrong or gets slow in it. A long file, a flag or an import that looks odd is not a finding by itself. Neither is an ordinary bug: if moving, merging or deleting code would not have prevented it, give it one line at the end and go on with the structure.
3. **Look before you claim.** Open every line you cite, on both sides of the link. Before you write "nobody uses this", "nothing checks this" or "these are the only copies", search the whole repo: tests, scripts, configuration and text formats too. Say which claims you ran, read or only suspect.
4. **Give the cheapest fix that removes the cause.** Prefer to move, merge or delete code. When a rule lives in two places, give the whole rule one home. Correcting the value that drifted, or patching around the cause, is a stopgap: call it one, and recommend the real fix first. Do not add an interface, a registry, a layer or a shared object unless two real users need it today. Do not join parts that live for different lengths of time.
5. **Check what the fix breaks:** saved data, other callers, tests that expect the old shape, and code that needs the thing you want to remove. Say so.
6. **The repo's own rules come first.** Judge against its documents and habits. An exception it explains, in a document, a comment or a commit, is not a finding unless the reason is gone.
7. **One cause, one item,** with all its places. No secrets or personal data in the report.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=coupling-cohesion-review event=start` before step 1, and `[skill-log] skill=coupling-cohesion-review event=end` after your report or when you stop early. If the caller gave you a task id, add `task=<id>` to both. Write both lines in the chat even when the report goes into a file, and keep them out of that file.

## Step 1: Read

- **The documents and the build files,** for the intended layers, the rules and the exceptions.
- **The code,** in full if you can. If it is too large, start with the entry points, the files that most others use, the files that change most, and the ones with names like `utils` or `manager`. Say what you skipped.
- **For a change:** the diff, the new files, and the old code that does something similar or handles the same data, even if the diff does not touch it. A change often copies a rule or goes around an owner that already exists.
- **The history,** if there is one: which files change together although neither uses the other, and which commits repaired the same thing in a second place. A trap that has already caught someone is worth more than one you imagine.

## Step 2: Look where reviews stop too early

First say the job of each important part in one sentence: the files and functions that change most, that most others use, or that are the longest. Where the sentence needs an "and", name the piece to move out and where it goes. These belong in the report even when no result is wrong today: the next change pays for them.

Then go through all six places. For each one, list every such place first, then judge them.

1. **One rule, several places.** Search for each limit, condition, format and default that decides something: in code, SQL, configuration, a second process. Compare the copies line by line. Have they drifted? Would a change have to touch both? The other way round, code that only looks alike and changes for different reasons must stay apart.
2. **One more of a kind.** Pick the kind of thing that the project adds most (a provider, a command, a type, a field) and walk one more through the code. How many files must learn about it? What happens if you forget one: an error, or a silent default?
3. **Hidden agreements.** A call that must come first and gives a plausible wrong result when it is missing. An event with one listener whose work the sender counts on. Text made for people that other code takes apart. Names, settings or message wording that two sides spell out on their own. A record without a type (a dictionary, a JSON blob) that several files fill and read by key.
4. **State with two owners.** For each stored value: who writes it, who replaces the record it sits in, and is the same fact kept somewhere else? Does each copy survive a restart, a full replace and a failed step?
5. **Behaviour in the wrong place.** Rules inside the wiring, the command line, the screen or a report, where no test reaches them and the next caller will miss them. A business rule in a file of general helpers, where nobody looks for it. A low part that needs a high one.
6. **Structure that does not pay.** One implementation behind a factory, options that nobody sets, copies of a type that change nothing, layers that only pass on, parameters handed through many functions to reach one, code that only tests call. One job cut into small pieces that always change together or work only in one order: join them. One function whose callers each pass their own fixed flags: give each caller its own few lines and share only what is the same, because one more option keeps the problem. Ask what it buys today. A test double, a second process or an outside contract is a real reason.

State with one owner behind its functions is fine, even at module level. So is a flag that passes on a choice somebody made, a loop that exists only in types, or a long file with one job.

## Step 3: Try it

When you say that something is wrong today, run it if that is safe and local, with the project's own classes and test helpers. Do the same with the claim that a copy has drifted or that a forgotten step gives no error. If the run shows something else, correct or drop the item.

## Step 4: Decide the order

Give one order, and use it everywhere in the report.

1. **First:** structure that already gives wrong results, the quickest fixes at the front.
2. **Then:** what the next likely changes will run into. Say which: "before you add another provider". Put a fix that others build on before them.
3. **Can wait:** the rest, each with the moment to do it. Never open with a small thing because it is easy.

**For a change,** a finding blocks the merge only if it gives wrong results, goes around a rule the project states, or gets much harder to undo later, such as a stored format or a public interface. Everything else can wait, even when it is cheap. Mark problems that are older than the change, and don't let them block it.

If the right answer depends on what the owner wants and no document settles it, ask that question instead of guessing. When a document and a test disagree about the behaviour, someone may have chosen it: ask which one is right.

## Step 5: Report

Answer in the chat unless a file was asked for. Keep it short: the reader's time is part of the cost.

- **Answer:** in two or three sentences, how healthy it is, what to fix first, and whether anything is over-engineered. For a change, whether it can merge.
- **Findings,** in the order of step 4: `file:line` for each side, what is wrong, how you know, the fix with its size and risk.
- **More structure than it needs:** what it costs now and the simpler shape. Put unused code here, one line each.
- **Leave alone:** what looks wrong and is right, one line each with the reason. This protects good code from the next reviewer.
- **Bugs seen on the way,** if any: one line each. You were not asked to hunt for them.
- **Limits:** what you did not read or run.

Use plain words. Name the harm, not the category. Give scores, colors or the classic type names only when the caller asks for them, or when another skill needs the term: they are in [references/types-and-scripts.md](references/types-and-scripts.md), with the scripts for large code bases and for checking a report file. Read [references/background.md](references/background.md) only before you change this skill.
