# Scripts, JSON list and categories

Read this when you must list candidates in a code base that is too large to read in full, or hand the list to another tool as JSON. A normal review does not need it, and its codes (R1, I2) do not belong in text that people read.

## Scripts

Both scripts are optional. They live in this skill's `scripts/` folder. `SKILL_DIR` below means the folder that holds this skill's `SKILL.md`. They need Python 3.8+ and the standard library only, and they are read-only: they write nothing except the file you pass to `--json`. `-I` runs Python in isolated mode, so files in the reviewed repo cannot change how a script behaves.

### `race_scan.py`: list race candidates

```bash
# List candidates in a repo, folder or file, with a per-file count.
python3 -I SKILL_DIR/scripts/race_scan.py <path>

# Only some kinds, a longer look-ahead, and every row saved as JSON.
python3 -I SKILL_DIR/scripts/race_scan.py <path> --kind check-then-act,read-modify-write --window 50 --json <scratch-folder>/races.json

python3 -I SKILL_DIR/scripts/race_scan.py --help
```

| Option | Use it when |
|---|---|
| `--window N` | Reads and their writes sit far apart (default 30 lines). The look-ahead stops at the next function start. |
| `--kind a,b` | You want only some kinds (see the table below). |
| `--json OUT` | You want every row as JSON to search or count later. |
| `--exclude GLOB` | You need to skip generated code, fixtures or vendored copies. You can repeat it. |
| `--include-tests` | You also want test files (skipped by default). |
| `--needs-wait` | The code runs on a single-threaded event loop and the state is in memory: drop windows with no wait inside. |

Each row is `file:line  kind  pattern  detail`. The kinds are:

| Kind | Pattern | What it flags |
|---|---|---|
| `check-then-act` | R1 | An `if` that checks state, then an action within the window |
| `read-modify-write` | R2 | A value read into a variable, changed, then written back |
| `select-then-update` | R2 | An SQL `SELECT` without `FOR UPDATE`, then a write |
| `stale-async-write` | R4 | State set from an async result with no cancel or latest-request check |
| `at-least-once` | R6 | A retry or message handler in a file with no deduplication key |
| `lifecycle` | R9 | A timer, listener, subscription, goroutine or task with no teardown in the file |
| `lock-across-wait` | R10 | A lock still held at an I/O call, sleep or `await` |
| `nested-locks` | R10 | A second lock taken while one is held |
| `shared-mutable` | R10 | Module-level or static mutable state (Python, JavaScript/TypeScript, Java-like, Go) |
| `cache-aside` | R11 | Cache read, then cache set, with no request coalescing |
| `spawn` | none | A place that starts concurrent work. Use it for the list of who can run at the same time. |

A row that says `guard seen: X` found a protection keyword near the window. **It does not mean the code is safe.** Check that the guard covers the whole window for every actor. A row is weak evidence on its own: open each one and work through step 2 of `SKILL.md`.

**Known blind spots:**

- The scanner reads lines with patterns, for every language. It does not parse code, follow calls across functions or files, or know which state is really shared.
- It cannot see design-level races: R3, R5, R7 and R8 mostly need reading, as do races across services, and races where the read and the write are in different functions.
- A check on a plain field or variable (`if (!item.id)` before an `await` that sets it) is not flagged. Find those by reading: they are a common source of duplicate work (R6) in async code.
- Frameworks that add locks, transactions or retries implicitly are invisible to it, in both directions.
- `lifecycle` and `at-least-once` look at the whole file, so a teardown or key elsewhere in the file hides the row.

### `check_races.py`: check the list and print the tables

```bash
python3 -I SKILL_DIR/scripts/check_races.py list.json              # check only
python3 -I SKILL_DIR/scripts/check_races.py list.json --markdown   # check, then print the tables
```

The input is a JSON array of items, or an object with an `items` array. The script checks:

- that every field a status needs is present and not empty;
- that ids are unique and statuses known;
- that each interleaving has at least 2 steps by at least 2 different actors, each step written as `"Actor: step"`;
- that locations look like `file:line` or `doc#section`;
- that patterns, impacts, triggers, severities and evidence grades are valid;
- the evidence rules below, and that a rare trigger is rated high at most;
- that races run from critical to low;
- that no value looks like a private key, a long random-looking key, a signed token or a credential value.

Each problem prints as a `FAIL` line. The script exits `0` and prints `OK` when the list passes, and exits `1` when it does not. Fix every `FAIL` and run it again. The tables print only when the list passes.

### Testing the scripts

If you change a script, run its tests first. They use the standard library only and run in about a second. `-B` stops Python from writing `__pycache__` folders into the skill.

```bash
python3 -I -B -m unittest discover -s SKILL_DIR/scripts/tests -t SKILL_DIR/scripts/tests

# Same tests, plus line coverage per script. Exits 1 if a test fails, 2 if coverage is below --fail-under.
python3 -I -B SKILL_DIR/scripts/tests/coverage_report.py --fail-under 95
```

## The list as JSON

Write the list as JSON first, check it, and print the tables from it with `check_races.py --markdown`, so the tables and the JSON stay identical. Write "Not timing" and "Limits" by hand after the printed tables. The report's "Looks risky, is safe" lines are the `dismissed` items.

Use one object per item:

| Field | Needed for | Value |
|---|---|---|
| `id` | all | unique, e.g. `R1`, `S1`, `D1` |
| `status` | all | `race`, `suspected` or `dismissed` |
| `location` | all | `file:line`, `file:start-end`, or `doc#section` for a design |
| `shared_state` | all | the state and its key, e.g. `coupon row (code)` |
| `window` | all | the first and last access, e.g. `is_redeemed() at 12 .. mark_redeemed() at 15` |
| `interleaving` | all | a list of at least 2 steps by at least 2 actors, each `"Actor: step"` |
| `invariant` | all | the rule it breaks (or would break) |
| `pattern` | race, suspected | `R1`–`R11` |
| `impact` | race, suspected | `I1`–`I9` |
| `trigger` | race | `outside`, `normal` or `rare` |
| `severity` | race (optional for suspected) | `critical`, `high`, `medium`, `low` |
| `outcome` | race, suspected | what happens |
| `evidence` | race | `reproduced`, `strong`, `weak` (`SKILL.md`, rule 4) |
| `reproduction` | race with `reproduced` evidence | the command you ran |
| `to_confirm` | suspected | the check that would settle it |
| `blocked_by` | dismissed | `file:line` of the protection, or of the code that shows it is benign |
| `also_at` | optional | other places with the same root cause |
| `fix_hint` | optional | the kind of fix, e.g. "conditional update", "unique constraint", "idempotency key" (a direction, not a patch) |
| `note` | optional | anything else, e.g. "the only protection is a deployment setting" |

```json
[
  {"id": "R1", "status": "race", "severity": "critical", "pattern": "R1", "impact": "I1", "trigger": "outside",
   "location": "redeem.py:12", "shared_state": "coupon row (code)",
   "window": "is_redeemed() at 12 .. mark_redeemed() at 15",
   "interleaving": ["A: is_redeemed -> false", "B: is_redeemed -> false", "A: credit 10", "B: credit 10"],
   "invariant": "a coupon credits once", "outcome": "two parallel requests credit 20 instead of 10",
   "evidence": "reproduced", "reproduction": "python3 -I repro_redeem.py --parallel 2",
   "fix_hint": "conditional update: UPDATE ... SET used = true WHERE code = ? AND used = false"},
  {"id": "D1", "status": "dismissed", "location": "cart.py:20", "shared_state": "cart row (cart id)",
   "window": "load() at 20 .. save() at 25", "interleaving": ["A: loads v1", "B: loads v1"],
   "invariant": "no added item is lost", "blocked_by": "cart.py:25", "note": "save() checks the version and retries"}
]
```

The script holds the list to these limits:

| Evidence | Allowed status |
|---|---|
| `reproduced`, `strong` | race, at any severity |
| `weak` | race at medium or low only, otherwise suspected |
| no observation | suspected only |

A suspected item may carry a severity of medium at most in the JSON. If its worst result would be higher, say so in `outcome`.

Set `trigger` to who can cause the overlap:

- **outside**: any outside caller can make the actors overlap on purpose, for example by sending parallel requests. Treat **every network endpoint** as outside-triggerable. Attackers can line up requests to within about a millisecond and can often widen a window, so a narrow window is **not** a defence.
- **normal**: it happens on its own under ordinary use: load, retries, slow networks, double clicks, several tabs, message redelivery.
- **rare**: it needs a fault or timing that no caller controls: a crash at a precise step, a failover, a long pause.

## Race patterns

For the `pattern` field. Give each item the one pattern closest to its root cause.

| # | Pattern | Mechanism | Typical shapes |
|---|---|---|---|
| R1 | **Check-then-act** | A check and the action that relies on it are separate steps, and the state can change between them (TOCTOU, time-of-check to time-of-use). | `if not used: use()`; `if balance >= x: withdraw(x)`; `if not exists(path): create(path)`; a uniqueness check in code instead of a unique constraint; a rate limit read, then incremented. |
| R2 | **Lost update** | Read, change, write back. Two actors read the same value and the second write erases the first. | `x = get(); x.n += 1; save(x)`; `SELECT` then `UPDATE` with the computed value; a JSON blob or settings document overwritten whole; `counter++` on shared memory. |
| R3 | **Order violation** | Code assumes A happens before B, and nothing enforces it. | Use before initialization (a handler runs before the page, module or connection is ready); a reply handled before the request is recorded; a "created" event processed after "updated"; config read before it loads. |
| R4 | **Stale or out-of-order result** | An async result arrives after a newer one, or after its context is gone, and still wins. | Search-as-you-type showing the older query's results; a slow response overwriting a fast one; a reply applied to a different item after navigation; polling overwriting a user's edit. |
| R5 | **Exposed partial state** | A multi-step change is visible halfway, or an object passes through a hidden sub-state. | Two writes without a transaction, read in between; a session or token created before its permissions are set; a file read while it is being written; a status set to "done" before the result is stored. |
| R6 | **Duplicate or replayed operation** | The same operation runs twice: retries, double submits, at-least-once delivery, replays. | A payment or email sent twice after a timeout retry; a message consumer with no deduplication key; a double-clicked button; a webhook re-delivered; a client retry after the server already committed. |
| R7 | **Message timing against faults** | A message, timeout or lease expiry lands at an unexpected moment relative to a crash, restart, failover or another message. | A message arrives before or after a node restarts; a timeout fires while the reply is in flight; a paused old leader writes after a new leader takes over (split brain, missing fencing token); messages from two senders reordered. |
| R8 | **Isolation anomaly** | Each transaction is correct alone, but the database's isolation level lets them interleave badly. | Two transactions each check "at least one on call" then both remove themselves (write skew); a read of two related rows that sees half of another transaction (read skew); an `INSERT` passes a check because the row didn't exist yet (phantom); a lost update inside a transaction at the default level. |
| R9 | **Lifecycle race** | Work outlives its owner, or teardown runs while work is still in flight. | A component, connection or request closed while a callback is pending; a timer, listener, subscription or background task never removed; a pooled object reused while an old callback still holds it; a cancelled request that still writes. |
| R10 | **Lock and memory fault** | Shared memory without the right lock, or locks used in a way that blocks or deadlocks. | Unprotected shared field or map; two locks taken in a different order on two paths (deadlock); a lock held across network I/O, sleep or `await`; double-checked initialization without proper memory ordering; a non-thread-safe object shared across threads. |
| R11 | **Stampede** | Many actors react to one event by doing the same expensive work at once. | A popular cache entry expires and every request recomputes it; every client reconnects at the same moment after an outage; retries with no backoff or jitter (retry storm); every replica runs the same scheduled job. |

## Impact categories

For the `impact` field. Give each item the **worst plausible** impact.

| # | Impact | What it looks like |
|---|---|---|
| I1 | **Security or limit bypass** | A once-only, limit, quota, balance, permission or authentication rule is broken: double spend, coupon or invite reuse, a rate limit exceeded, a role check on half-written state, a verification step skipped. |
| I2 | **Data corruption or loss** | Stored data ends up wrong, partial or gone: lost updates, duplicate records, orphaned rows, a counter that drifts, a file left half-written. |
| I3 | **Wrong or stale result** | The system shows or returns the wrong value, with no stored damage: an old search result, a flickering status, a wrong total on screen. |
| I4 | **Crash** | An unhandled error: use of a closed resource, a null from an uninitialized dependency, a concurrent modification error. |
| I5 | **Hang, deadlock or outage** | Threads, workers or a whole service stop: deadlock, livelock, a lock held across slow I/O that drains the pool, a retry storm that keeps a dependency down. |
| I6 | **Wasted resources** | CPU, memory, network, database or money spent on duplicate or useless work: a stampede of recomputation, duplicate jobs, duplicate paid API calls, work for results nobody reads. |
| I7 | **Resource leak** | Something acquired is never released: timers, listeners, tasks, goroutines, connections, memory held by forgotten callbacks. |
| I8 | **Cross-user data exposure** | One user sees another user's data: shared mutable state across requests, a cache key without the user, a response delivered to the wrong session. |
| I9 | **Silent divergence** | Copies of the same state disagree with no error: cache and database, replicas, client and server, two services. |
