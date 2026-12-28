---
name: race-condition-review
description: "Find race conditions: bugs that appear only when things happen in an unlucky order. Works on source code, pseudo code or a design, in any language: frontend, backend, databases, event loops, threads, queues, distributed systems. Lists what can run at the same time and what it shares, then looks hardest where reviews usually miss races (a value read before a wait and used after it, messages that overtake each other, stops and timeouts that meet work in progress, names and numbers that get reused, guards that cover only part of the window, crowds that start the same work at once). Every item has the exact bad order of steps, the rule it breaks, a severity and an evidence grade. Read-only; tries races only on local copies. Optional stdlib Python scripts list candidates and check the list. Use to find race conditions, timing bugs, double processing, lost updates, stale results or deadlocks, or to answer 'what if two of these happen at once?'. Not for general bug hunting or speed reviews."
version: 2.1.0
tags: [concurrency, race-condition, toctou, atomicity, distributed-systems, event-driven, idempotency, isolation, deadlock, security, code-review, design-review]
---

# Race Condition Review

Find the bugs that depend on timing, and say what each one breaks. You return a list. Someone else fixes it.

You already find the plain cases without being told: check-then-act, lost updates, a missing lock, a retry with no key. Do that, but don't write up the method. Spend your effort on step 2.

## Rules

1. **Read-only and local.** Never edit the reviewed code. Keep experiments in a scratch folder outside it. Never send parallel or repeated requests to a shared or deployed system: a race test is a burst of traffic.
2. **The order must be the cause.** A race has two sides, a bad order and a good one. Write the shortest bad order, step by step, with who does each step, and check that the same steps in another order work. It is an ordinary bug, however serious, when the real cause is a call that never returns, an error or interrupt that skips a cleanup, or a caller who breaks a documented rule. Put it under "Not timing", and don't count it as a race.
3. **Name the rule that breaks,** in plain words: "a coupon credits once", "the screen shows the latest search". If no order breaks a rule that the code, its documents or its users rely on, or the documents allow the result (a stated time limit, for example), it is not a finding.
4. **Grade the evidence.** *Reproduced*: you forced the bad order and saw the result. *Strong*: you read both sides from start to end and nothing orders them. *Weak*: you read only part. Critical and high need reproduced or strong. In a design, a gap between two described steps with nothing to order them is strong.
5. **"Suspected" is for a missing fact, not for modesty.** Use it only when something you cannot see decides whether the race exists, after you looked for it in the code, the comments and the documents. Still write the full bad order and the worst result, and name the check that settles it.
6. **"Safe" needs proof too.** Name the line that orders the steps. Then check that it still holds when a call fails, times out or is cancelled.
7. **One cause, one item.** List the other places under it. No secrets or personal data in the output.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=race-condition-review event=start` before step 1, and `[skill-log] skill=race-condition-review event=end` after your list or when you stop early. If the caller gave you a task id, add `task=<id>` to both. Write both lines in the chat even when the list goes into a file, and keep them out of that file.

## Step 1: List who and what

Read the named code in full, and the code that calls it or shares its data. For a change, also read the older code that touches the same data, because new code often breaks an order that the old code relied on. If nobody named the code, start where a limit or a once-only rule is enforced, where state changes in several steps, and where messages, retries or background jobs come in.

Make two short lists for yourself:

- **Who can run at the same time.** Not only threads: requests from one user, a second click, a retry, a redelivered message, a timer, another tab, a second process or replica, a restart, a crash.
- **What they share.** Data in memory, rows, files, caches, locks. Also things that are easy to forget: the order of messages in an output, a slot in a queue, a process id, a "connected" flag, the answer that someone is waiting for. Search for every place that writes each one.

In a single-threaded event loop, nothing can step in between two lines unless there is a wait (`await`, a callback, input or output) between them. Files, rows and caches can still be changed by another process.

## Step 2: Look where reviews miss races

Go through all six. For each one, first list every such place in the code, then check each place. Don't stop at the one you already suspect.

1. **Waits.** For each wait, list what was read, counted or decided before it and is used after it: an id, a count, a base version, a "still wanted?" check, an error about something that has been replaced since. A value stored when work is queued and used when it starts is the same case. Who can change it in between?
2. **Order.** For each place where results come out (a thread, a stream, a log, a screen, a stored value), ask whether two senders can be on their way at once. What if the first one is slower, fails and is sent again, or has several parts? Does a new item pass the ones that wait? Does one slow item hold up everyone else?
3. **Endings.** For each stop, cancel, timeout, expiry, disconnect and shutdown, try it at each stage of the work: accepted but not started, waiting in a queue, in the middle, finished but not reported, and twice. Work handed to something that is about to end can be lost even though the handover succeeded. An answer that arrives after its question closed can be taken for something new. Two limits on the same wait can fire in the wrong order.
4. **Reused names.** Find each id, path, version, key, slot or lease that can stand for a different thing later. Can someone act on the new thing while meaning the old one? Typical cases: delete and create again, clean-up against reuse, an old owner that wakes up after a new one took over.
5. **Guards.** For each lock, transaction, flag, unique key, "only once" check and queue, ask whether it covers **every** writer, in every process, from the first read to the last write. A lock in one process does not protect a file or a row from another. A transaction at the default isolation level often still allows lost updates. A flag that is set after a wait protects nothing during it. If two locks are taken, is the order always the same?
6. **Crowds.** Find each moment when many start the same work together: a cache entry expires and every request loads it, a server stops and every client connects again after the same fixed delay, every replica starts the same job at the same time. Is that work heavy enough to block others?

Then look at each race you found and ask where else the same shape occurs.

## Step 3: Try it

Force the bad order for each critical and high item, and for others where it is cheap: hold one side at the wait with a latch or a delay, let the other side run, then release. One run that goes well proves nothing. If a run shows something else, correct or drop the item. When an item depends on how a library or the platform behaves, watch the real one if that is safe and local.

## Step 4: Report

Answer in the chat unless a file was asked for. Lead with the true answer: how many harmful races, the worst one, and any suspected item that would be serious. If there is none, say "no harmful race" first. An empty list is a good result.

- **Races**, most urgent first: severity, `file:line` (or the section of a design), the bad order, the rule it breaks and who notices, evidence, and the fix idea in one line. Say if the race is older than the change under review.
- **Suspected**, each with the check that would settle it.
- **Looks risky, is safe**: one line each, with the line that protects it. Say when the protection is only a setting, such as "one worker".
- **Not timing**: other bugs you met, one line each with severity. Mention a serious one at the top too, as what it is.
- **Limits**: what you did not read or could not run.

Use plain words, not codes for patterns or impacts.

| Severity | Use it when |
|---|---|
| **Critical** | An outsider can cause it on purpose and get past a limit or a permission, see another user's data, or destroy important data |
| **High** | Normal use loses or corrupts data, skips a safety check, does something twice that must happen once, does what the user cancelled, or stops the service |
| **Medium** | It shows a wrong value or order, leaks something, or loses work, and needs unusual timing or a fault |
| **Low** | It is cosmetic, or it repairs itself |

Outsiders choose their timing, so a short window is no reason to rate lower when an outsider can reach it. Extra load alone ranks below wrong or lost data, unless it can take the service down.

If another tool will read the list, or you want a script to list candidates in a large code base, read [references/scripts-and-json.md](references/scripts-and-json.md). Read [references/background.md](references/background.md) only before you change this skill.
