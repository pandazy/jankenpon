---
name: performance-review
description: "Find what makes code slow, makes it block or makes it grow, or will at the expected size, and say what to fix first. Works on a complaint ('search became slow'), a change, a package or a whole repo, in any language. Follows the slow path from the start to its real cause, measures at two sizes on a local copy, and looks hardest where reviews usually stop too early (a cost hidden behind a harmless call, an index or cache that does not work, things that are added and never removed, text patterns that explode, one wait that stops everybody, rare moments with a lot of work). Every finding has the symptom people notice, the exact code that causes it, the size at which it hurts, and the cheapest fix that keeps the module boundaries. Also says what is fine as it is. Read-only: it reports, it does not optimize. Use when asked why code is slow, to find bottlenecks, hot paths, N+1 queries, memory growth or scaling limits, or to answer 'will this scale?'. Not for general bug hunting, races or code structure."
version: 2.2.1
tags: [performance, profiling, bottlenecks, complexity, scalability, latency, memory, code-review]
---

# Performance Review

Tell the owner what is slow or soon will be, which code causes it, and what is the least they can do about it. You return a report. Someone else changes the code.

The plain cases need no method: a query for each item, a loop in a loop, a file read on every call. Report the ones that matter. Steps 2 and 3 are for the ones that reviews miss, and they come on top.

## Rules

1. **Read-only and local.** Never edit the reviewed code. Measure on a copy in a scratch folder, with local or made-up data. Never send load to a shared or deployed system. Read its logs and metrics only if you were given them or already have access. At the end, stop what you started and delete large test data.
2. **Symptom and cause, both.** Each finding says what someone notices and at what size, and which `file:line` causes it and how. Name code, never people.
3. **The size decides.** A slow method on ten items is fine. Look for the real numbers: how many, how often, how large, and which target. They are in the documents, settings, limits in the code, test data and logs. If there is no number, say which one you assumed.
4. **Show how you know:** measured, read, or only suspected. A serious finding that you only suspect comes with the check that would settle it. Call a part fine only if you opened it and know its size. Otherwise it belongs under limits.
5. **Give the cheapest fix that removes most of the cost, inside the code that owns the work.** Try these in order: a better method or query in the owner; a call that takes many items at once; a cache inside the owner, with a limit and a rule for when an entry is dropped; moving the work to where the data is. A fix that goes around an owner or shares its state needs a measured, serious problem and no better way; say what it will cost later.
6. **Check what the fix breaks:** the result and its order, data that is now out of date, late or repeated input, other callers, and rules in the project's documents.
7. **Simple beats slightly faster.** No fix for rare or small work. If existing code is complicated for speed that nobody needs, say so.
8. **One cause, one item,** with all its places. No secrets or personal data in the report.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=performance-review event=start` before step 1, and `[skill-log] skill=performance-review event=end` after your report or when you stop early. If the caller gave you a task id, add `task=<id>` to both. Write both lines in the chat even when the report goes into a file, and keep them out of that file.

## Step 1: Read

Read the documents, the settings and the code in scope, in full if you can. For a change, read the diff, the new files and the busy code they join. Write down every stated target.

Write down the **busy entry points** too: the pages, endpoints, jobs or pieces of code that are used most. Take them from the request or the project's documents. If neither names any, look for the obvious ones in the code: the front page (the portal, home or sign-in page where visitors arrive), the main routes, the busiest job, a function that many paths call. List up to five as options, each with the reason you picked it, and let the user choose several or add their own. Ask this before you measure anything, and stop there until they answer: it decides where you look first. If nobody can answer, for example in a subagent, count only the front page as busy, and say so in the report.

Then list what runs for each request, event, item, frame, minute and day. For each entry, how often times how long is its cost. Start with the largest, but keep the list: step 3 goes through all of it.

## Step 2: Follow the time

Take each complaint first, then each stated target, also the ones that nobody mentioned. For a change, take the targets it can touch. Follow each one from the place where someone notices it to its end, through every layer.

1. **Run the whole path** if that is safe and local, at the real size and at one other size. If twice the data takes clearly more than twice the time, find out why. Repeat the run. For a job that takes hours, run a part and multiply. Count calls, queries, rows and bytes as well as time, because counts do not change on a busy machine.
2. **Profile it.** Run the path under the platform's usual profiler, after a real start with full data, and explain each of the top entries. A profile shows costs that nobody would guess from the code.
3. **Make the parts add up.** Split the time over the causes you found. If they explain only part of it, there is another cause: keep looking. The first cause you find is often not the main one. Do not blame the disk, the network or a busy machine without measuring that part.
4. **Ask, do not assume,** that an index or a cache works: get the query plan and the hit count.
5. **Walk the busy paths line by line,** the largest first. At each loop and each call ask: how often does it run, what does it search, copy or wait for, how large is that with full data, and does anyone use the result? Open the call. If it goes into a library, know what it costs with these sizes.

Call a target met only after you ran its path with full data and in the state it is really in, for example after a restart or in the busiest hour.

If you cannot run it, work out the counts from the code and the numbers, and call the result an estimate.

## Step 3: Look where reviews stop too early

Go through all six. For each one, list every such place first, then judge them by size.

1. **Cost behind a harmless name.** A property, a small helper, a comparison or a log line that runs a query, reads a file or scans a list two layers down. Open every call inside a loop or a busy path.
2. **Savings that do not save.** An index that cannot be used, because of a function on the column or two different types. A cache whose key never repeats. A map or a set that is slow with the real keys or sizes. Shared or grouped work that is split again by one value that differs for each user.
3. **Added, never removed.** For each list, map, cache, listener, timer and file that grows: who removes the entry, and does that happen on every way out (done, cancelled, failed, never finished)? The other way round, for each thing that ends, such as a session, a job or a screen: find every place where it was registered, and check that it leaves each one. Work out the growth for each day.
4. **Text patterns.** Search for every regular expression in scope, in small helpers and imports too. They look harmless, so do not judge them by eye: run each one that reads outside text on a long text that almost matches, at two lengths: long runs of spaces, cut-off lines, many repeated parts.
5. **One wait that stops everybody.** Slow or blocking work on the only thread. A lock or a transaction held during a network call. One client, pool or queue for urgent and unimportant work, where a limit or a pause on one holds up the other. A limited number of slots or connections, kept by work that only waits, perhaps for a person.
6. **Rare moments with a lot of work.** Start, midnight, reconnect, catching up, the largest customer, the oldest record. How long does everything else wait? Does the largest real case finish inside each fixed time limit?

## Step 4: Rate and order

Give each finding one severity, by what happens at the real or expected size:

| Severity | Use it when |
|---|---|
| **Critical** | In normal use, at least once a day, the service stops, freezes for seconds or runs out of memory |
| **High** | A stated target is missed because of this, alone or together with others; something grows until it reaches a limit; the service can stop in a rare moment; it causes a complaint you were given; or it clearly slows a busy entry point or most of the busy paths, and no stated target covers them |
| **Medium** | Every target holds, but it takes a clear part of the room that is left; it will hurt at the growth you expect; or it clearly slows a path that runs every day, but no busy entry point and not most of the busy paths |
| **Low** | It is real, but small at every size you expect, or on a path that rarely runs and holds nothing else up |

When several findings together miss one target, each one that takes a tenth of the limit or more is high, even if the target would hold once the others are fixed.

Rate by what depends on it in the code. Find every caller, follow each one to the request, job or event that starts it, add what waits behind it on the same thread, lock or pool, and count how often those paths run. One caller in the busiest loop outweighs thirty that run once at start. Take the numbers from the project and from what you were given. If only a guess of yours makes a finding critical or high, rate it without the guess, and say at which load it would rise.

A busy entry point needs no visit numbers. Follow its imports and calls to the slow code, and count only what its user or caller waits for. An option that the user did not choose is rated like any other path.

Run the check before you rate something critical or high that you only suspect. If you cannot, write "suspected" next to the severity.

Then put them in order:

1. **First:** critical and high. Start with the complaints you were given, the worst one at the front, each with every fix it needs. Then anything that can stop the whole service, even if it is rare, and what else hurts people today. Within one severity, the one that slows the most calls goes first.
2. **Then:** medium. Say at what size it breaks.
3. **Can wait:** low, each with the size or the moment that makes it worth doing.

For the top items, make the fix in your copy and measure the whole path again when that is quick. Say whether the fixes together reach the target. If you did not try it, call the gain an estimate, and never promise that one fix solves a complaint whose time you have not fully explained.

**For a change,** critical and high findings block the merge. Rate problems that are older than the change in the same way, but mark them as older, and don't let them block it. Old code that the change now runs more often, or with more data, is the change's problem.

If you tell the owner to watch for a sign, such as a log line or a metric, check that the code would really show it.

## Step 5: Report

Answer in the chat unless a file was asked for. Keep it short: the reader's time is part of the cost.

- **Answer:** in two or three sentences, what is wrong, what to fix first, and whether it will hold at the expected size. For a change, whether it can merge.
- **Targets,** if there are any: one line each. Is it met today, will it be met at the expected size, and how do you know?
- **Findings,** in the order of step 4, one short block each: the severity, the symptom, what depends on it (the callers and paths, and how often they run) and the size, `file:line` and what it does, how you know with the numbers, the fix with its effort and risk.
- **Fine as it is:** what looks slow and is not, one line each with the reason. This saves the next reviewer from "fixing" it.
- **Checked:** one line for each of the six places in step 3, with what you searched and what you found.
- **Bugs seen on the way,** if any: one line each. You were not asked to hunt for them.
- **Limits:** what you did not read or run, the sizes you assumed, and which entry points you counted as busy if nobody named them.

Use plain words. Apart from the severity, no type codes, scores or glossary unless the caller asks for them.

## Only if asked: how many people use it

Don't look for this by yourself: it leads away from the code. If the user asks, finish the review first. Then search as a separate task, in a subagent if you have one, for the top findings only. Use the project's documents, usage metrics, access logs or code search, read-only and only where you already have access. Add one line to each finding: the total (never names), its source and date, or "not found". The severity stays. If the number would change what to fix first, say so and let the user decide.

Read [references/background.md](references/background.md) only before you change this skill.
