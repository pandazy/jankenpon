# Scripts, JSON list and categories

Read this when you must rank code to review, list the logic nodes of code that is too large to hold in mind, or hand the list to another tool as JSON. A normal review does not need it.

## Scripts

Both scripts are optional. They live in this skill's `scripts/` folder. `SKILL_DIR` below means the folder that holds this skill's `SKILL.md`. They need Python 3.8+ and the standard library only, and they are read-only: they write nothing except the file you pass to `--json`. `-I` runs Python in isolated mode, so files in the reviewed repo cannot change how a script behaves.

### `nodes.py`: rank candidates and list logic nodes

```bash
# Rank functions as review candidates (uses git history when there is one).
python3 -I SKILL_DIR/scripts/nodes.py rank <repo-or-folder> --top 20

# List every logic node of a file or folder, or of one function.
python3 -I SKILL_DIR/scripts/nodes.py nodes <file-or-folder> --function <name>

# Only some families, with the full result saved as JSON.
python3 -I SKILL_DIR/scripts/nodes.py nodes <path> --family boundary,error-path --json /tmp/nodes.json

python3 -I SKILL_DIR/scripts/nodes.py --help
```

| Option | Use it when |
|---|---|
| `--top N` (rank) | You want more or fewer rows (default 25). |
| `--commits N` (rank) | You want more or less history (default 500 recent commits). |
| `--no-history` (rank) | Version history is missing, huge or not relevant. |
| `--function NAME` (nodes) | You want one function. `NAME` matches the full name (`Class.method`) or its last part. |
| `--family a,b` (nodes) | You want only some families: `decision`, `hidden`, `coercion`, `data-flow`, `boundary`, `resource`, `error-path`. |
| `--json OUT` | You want every result as JSON to search or count later. |
| `--exclude GLOB` | You need to skip generated code, fixtures or vendored copies. You can repeat it. |
| `--include-tests` | You also want test files (skipped by default). |

The rank score is `(v(G) - 1) + 3 × sinks + 2 × sources + 0.5 × min(commits, 10) + fix commits`. A fix commit is one whose subject mentions fix, bug, hotfix, patch or regression. The score only orders your reading list. It never sets severity.

The `nodes` output gives one header per function (`file:line name v(G)=… decisions=… exact|approx`) and then one row per node: line, family, kind and detail. The kinds are:

| Family | Kinds |
|---|---|
| `decision` | `if`, `for`, `while`, `case`, `catch`, `and`, `or`, `ternary`, `nullish`, `elvis`, `when-branch`, `comprehension`, `assert`, plus the gap hints `if-chain-no-else` and `switch-no-default` |
| `hidden` | `division`, `modulo`, `index-or-key`, `parse`, `network-call`, `network-no-timeout`, `loop-no-exit`, `recursion`, `may-return-undefined`, `not-null-assertion`, `type-assertion`, `next-no-default` |
| `coercion` | `loose-equality`, `parseInt-no-radix`, `optional-chaining`, `template-interpolation` |
| `data-flow` | `maybe-unassigned`, `mutable-default` |
| `boundary` | `source`, `sink:sql`, `sink:shell`, `sink:code`, `sink:html`, `sink:file`, `sink:deserialize`, `sink:object-merge`, `sink:regex`, `sink:outbound-request` |
| `resource` | `acquire-no-release` |
| `error-path` | `catch-swallows`, `catch-returns-default`, `bare-catch`, `error-ignored` |

The header's `decisions` count is `v(G) - 1`. One row can count more than once (`a and b and c` is one `and` row worth two decisions), and the gap hints count zero. Use the rows as a reading list: open each one and work through step 2 of `SKILL.md`. A row is weak evidence on its own.

**Known blind spots:**

- Python is parsed exactly. JavaScript/TypeScript, Java, Kotlin and Go are scanned with patterns, so their `v(G)` and rows are approximate. Unusual syntax, macros and generated code can be missed or misread.
- Code outside any function (module top level) is not listed.
- `maybe-unassigned` and `mutable-default` exist for Python only. Data flow in other languages needs reading.
- State-and-order nodes, `+` between strings and numbers, and most concurrency faults are not detected.
- In the error-path family, only handlers that hide the error are listed (and, in Go, results discarded with `_`). A `finally` that can throw, an unread result in other languages, a promise started without `await`, and a catch that receives the wrong error are not listed. Find them by reading (`SKILL.md`, step 2, "Error paths").
- A sink is flagged only when its argument looks built or variable. A constant argument passed through a variable looks variable.

### `check_loopholes.py`: check the list and print the tables

```bash
python3 -I SKILL_DIR/scripts/check_loopholes.py list.json              # check only
python3 -I SKILL_DIR/scripts/check_loopholes.py list.json --markdown   # check, then print the tables
```

The input is a JSON array of items, or an object with an `items` array. The script checks:

- that every field a status needs is present and not empty;
- that ids are unique and statuses known;
- that locations look like `file:line`;
- that each trigger is a concrete value;
- that categories, severities and evidence grades are valid;
- the evidence rules of `SKILL.md`, rule 3;
- that loopholes run from critical to low;
- that no value looks like a private key, a long random-looking key, a signed token or a credential value.

Each problem prints as a `FAIL` line. The script exits `0` and prints `OK` when the list passes, and exits `1` when it does not. Fix every `FAIL` and run it again. The tables print only when the list passes.

### Testing the scripts

If you change a script, run its tests first. They use the standard library only and run in about a second. The git-history test skips itself when git is not installed.

```bash
python3 -I -m unittest discover -s SKILL_DIR/scripts/tests -t SKILL_DIR/scripts/tests

# Same tests, plus line coverage per script. Exits 1 if a test fails, 2 if coverage is below --fail-under.
python3 -I SKILL_DIR/scripts/tests/coverage_report.py --fail-under 98
```

## The list as JSON

Write the list as JSON first, check it, and print the tables from it with `check_loopholes.py --markdown`, so the tables and the JSON stay identical. The script checks the evidence rules of `SKILL.md`. Write the "Error paths checked" and "Neighbours checked" sections by hand after the printed tables.

A JSON array with one object per item:

| Field | Needed for | Value |
|---|---|---|
| `id` | all | unique, e.g. `L1`, `S1`, `D1` |
| `status` | all | `loophole`, `suspected` or `dismissed`. `dismissed` is optional: use it for a risky case that only one check blocks, so the reader sees what the protection rests on |
| `location` | all | `file:line` or `file:start-end` |
| `node` | all | the logic node, e.g. `reduce with +` |
| `missing_case` | all | the case the node does not handle |
| `trigger` | all | a concrete input value |
| `category` | loophole, suspected | `C1`–`C10` |
| `severity` | loophole (optional for suspected) | `critical`, `high`, `medium`, `low` |
| `outcome` | loophole, suspected | what happens |
| `evidence` | loophole | `reproduced`, `strong`, `weak` (`SKILL.md`, rule 3) |
| `reproduction` | loophole with `reproduced` evidence | the command you ran |
| `to_confirm` | suspected | the check that would settle it |
| `blocked_by` | dismissed | `file:line` of the blocking check |
| `also_at` | optional | list of other `file:line` places with the same root cause |
| `note` | optional | anything else, e.g. "this check is the only protection" |

```json
[
  {"id": "L1", "status": "loophole", "severity": "high", "category": "C3", "location": "calc.js:14",
   "node": "reduce with +", "missing_case": "amount is a string", "trigger": "[{\"amount\":\"10\"},{\"amount\":\"2\"}]",
   "outcome": "returns \"0102\" instead of 12", "evidence": "reproduced", "reproduction": "node -e \"...\""},
  {"id": "D1", "status": "dismissed", "location": "band.py:7", "node": "if/elif", "missing_case": "size is 0",
   "trigger": "size = 0", "blocked_by": "band.py:5", "note": "the guard raises first"}
]
```

## Consequence categories

Classify each loophole by its **worst plausible outcome**. Give it one category: pick the worst, and mention the others in the outcome text.

| # | Category | What it looks like | Examples |
|---|---|---|---|
| C1 | **Crash** | An unhandled error stops the request, job or process. | Null or undefined dereference; integer division by zero; index out of range; uncaught parse error; failed assertion; stack overflow from unbounded recursion. |
| C2 | **Injection** | Untrusted input reaches an interpreter without escaping or parameters. | Query built by string join; shell command built from input; HTML or script output without encoding; file path built from input (path traversal); template injection; unsafe deserialization; log injection; prototype pollution through a merge of input objects. |
| C3 | **Wrong result** | The code returns or stores a wrong value with no error. | `"undefined"`, `"null"`, `"NaN"` or `"[object Object]"` in output; `"10" + 2 === "102"`; off-by-one; float rounding on stored totals; integer overflow; time-zone or daylight-saving shift; truncation; a default used where the real value was missing. |
| C4 | **Security bypass** | A permission, ownership or limit check is skipped, or *fails open*, on some path. | A check that an error path skips; `if (role !== 'admin')` when `role` is undefined; an ownership check present on one handler but missing on its twin; a limit enforced on create but not on update. |
| C5 | **Data corruption or loss** | Stored data ends up partial, inconsistent or gone. | A multi-step write with no transaction or rollback; an exception between two writes; a lost update (read, change, write with no version check); silent truncation at a column limit; a delete that matches more than intended. |
| C6 | **Hang or resource exhaustion** | The code stops responding, or uses unbounded memory, CPU or connections. | A loop whose exit is never reached for some input; a regex with catastrophic backtracking (ReDoS); an allocation sized by the input; a network call with no timeout; a retry loop with no limit or backoff. |
| C7 | **Concurrency fault** | The result depends on timing. | A race on shared state; check-then-act (TOCTOU) on files or records; a deadlock from lock order; a duplicate request or message applied twice. |
| C8 | **Silent failure** | An error is hidden, so the caller believes it worked. | A `catch` that logs and continues; an error turned into an empty list or a default; a success status after a failed write; a promise with no `await` or rejection handler. |
| C9 | **Sensitive data exposure** | Secrets or personal data leak through a side channel. | Stack traces or internal errors returned to the client; tokens or personal data in logs; an error message that reveals whether a record or account exists. |
| C10 | **Resource leak** | Something acquired is not released on every path. | A file handle, connection, lock or temporary file not closed on the error path; a listener or timer never removed. |
