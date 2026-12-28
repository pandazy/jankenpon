---
name: logic-gap-review
description: "Find bugs in the cases code never wrote down: the input, failure or moment that nobody handled. Reads the code with the whole files around it, looks hardest where reviews usually miss bugs (things that start, stop or end early; errors sent to the wrong branch; checks that let everything through when they fail; success reported too soon; a sibling that handles what this code forgets), traces each case to a real input, and runs it when that is safe. Read-only; returns a graded list of loopholes, each with a concrete trigger and what goes wrong, for fix or triage work elsewhere. Any language. Optional stdlib Python scripts rank code to review, list logic nodes and check the list. Use to hunt edge-case bugs, find missing branches, review logic for loopholes, or answer 'what inputs break this?'. Not for style, design or speed reviews."
version: 2.0.1
tags: [code-review, bugs, edge-cases, error-handling, lifecycle, robustness, security]
---

# Logic Gap Review

Find the cases the code never wrote down, and say what each one breaks. A **loophole** is a missing case that a real input, failure or moment can reach and that ends badly. You return a list. Someone else fixes it.

You already check boundaries, empty values, type mix-ups and missing branches without being told. Do that, but don't write it up. Spend your effort on step 2.

## Rules

1. **Read-only and local.** Never edit the reviewed code. Keep probes in a scratch folder outside it. Never send a trigger to a shared or deployed system, and use only harmless markers to show an injection.
2. **A real trigger for every item.** Give a concrete value, failure or order of events, and trace it back to an entry point. A public function is an entry point, even if no caller sends that value today. If a check on the way blocks the case, it is not a loophole.
3. **Grade the evidence.** *Reproduced*: you ran it and saw it. *Strong*: you read the whole path and nothing blocks it. *Weak*: you read only part of the path. *Guess*: no observation. Critical and high need reproduced or strong. A guess, or a weak item that would be high, goes under "Suspected" with the check that would settle it.
4. **"Fine" needs a reason too.** Before you clear a risky spot, follow it to what the user or the caller ends up with. "It does not crash" is not "it works".
5. **One cause, one item.** List the other places under it.
6. **No secrets** or personal data in the output. Cite the location.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=logic-gap-review event=start` before step 1, and `[skill-log] skill=logic-gap-review event=end` after your list or when you stop early. If the caller gave you a task id, add `task=<id>` to both. Write both lines in the chat even when the list goes into a file, and keep them out of that file.

## Step 1: Choose what to read

Use the code the user named. Read each changed file in full, its callers, and the older code that the change now depends on more than before. Bugs in that older code count: say that they are older. If nobody named the code, rank it with the script in [references/scripts-and-json.md](references/scripts-and-json.md) and review the top few.

## Step 2: Look where reviews miss bugs

Go through all five. For each one, first list what the code has of that kind, so that you don't check only the case you already suspect.

1. **Lives.** List each thing that starts and ends: process, job, session, message, timer, lock, connection, file. For each, ask what happens when:
   - it ends early, late, twice or never;
   - something reaches it while it starts, or just after it ended;
   - the program shuts down or restarts while it runs or waits in a queue;
   - it ends, but its output, children or cleanup are not finished.
2. **Error paths.** For each `catch`, error return and unread result, name the kinds of error that can reach it (not found, no permission, timeout, bad content, a thrown callback). Two kinds that need different handling but share a branch are a loophole. So are a failed read treated as "empty", a `try` that covers more or less than its call, a cleanup that can throw, and work started but never awaited.
3. **Guards that can't decide.** For each permission, limit or safety check, ask what happens when it times out, crashes, gets unreadable input or finds no rule. It must refuse. Then ask whether it checks everything the action will touch, and whether an answer applies to exactly the thing that was asked about.
4. **Promises.** Find each place that tells a user or caller "done", "sent" or "saved", and each place that drops something. Is it true at that moment? If it fails later, who finds out?
5. **Neighbours.** Compare the code with its siblings (the other handler, the create and update pair), its own comments and types, the spec or plan if you were given one, and the code that uses its result. A guard or rule that one side has and the other lacks is a strong lead.

## Step 3: Run it

Reproduce each critical and high item, and others where it is cheap. When an item depends on how a tool, a library or the platform behaves, watch the real one do it if that is safe and local, instead of trusting a comment or a test double. If a run shows something else, correct or drop the item.

## Step 4: Report

Answer in the chat unless a file was asked for. Lead with the number of loopholes and the worst one. Then:

- **Loopholes**, most urgent first: severity, `file:line`, trigger, what goes wrong and for whom, evidence, and the fix idea in one line.
- **Suspected**, each with the check that would settle it. Don't list doubts that the documentation you were given already answers.
- **Error paths checked**: one table row per error that ends in the wrong place (where, which error, what it should mean, what happens). Name the ones that were fine in one line, with the reason.
- **Neighbours checked**: one line per comparison, with its result.
- **Limits**: what you did not read or could not run, and the one check that would change the list most.

Leave out remarks about missing features, style and design choices that the documentation states. If the code is sound, say so. An empty list is a good result.

| Severity | Use it when |
|---|---|
| **Critical** | An outsider can run code, get past a permission or destroy important data |
| **High** | A normal event stops the service, loses work or data, skips a safety check, exposes secrets, or stores a wrong value |
| **Medium** | It needs an unusual but valid event, shows a wrong value, or hides a real failure |
| **Low** | It needs another fault first, or the harm is cosmetic |

If another tool will read the list, write it as JSON: the fields, the categories and the checking script are in [references/scripts-and-json.md](references/scripts-and-json.md). Read [references/background.md](references/background.md) only before you change this skill.
