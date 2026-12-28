# Type names, scores and scripts

Read this when the caller asks for the classic type names, scores or colors, when another skill needs a term, when the code base is too large to read in full, or when you want to check a report file. A normal review needs none of it.

## Types and scores

The names are the public vocabulary of structured design. Each type has a score from 0 to 10, and 10 is best.

| Color | Score | Meaning |
|---|---|---|
| Green | 7–10 | Keep it, unless it has more structure than it needs. |
| Yellow | 4–6 | Fix it when someone works on that code anyway. |
| Red | 0–3 | Give a fix. A red item must rest on code you read. |

A score describes the shape, not the urgency. The order of work still comes from step 4 of `SKILL.md`.

Pick one type for each finding: the worst one that clearly applies.

### Coupling types (best → worst)

| Type | Score | What it looks like | Typical signals |
|---|---|---|---|
| **None / message** | 10 | Units talk only through a narrow, published contract (events, a queue, a versioned API) and share nothing else. | Publish/subscribe; versioned endpoints; no shared imports beyond the contract. |
| **Data** | 9 | A caller passes only the plain values the callee needs. | Short parameter lists of simple values; dependencies passed in as parameters. |
| **Stamp** | 7 | A caller passes a whole record, but the callee uses only part of it. | `fn(user)` that reads only `user.id`; wide objects threaded through many layers. |
| **Control** | 5 | A caller passes a flag that decides *what* the callee does. | Boolean / mode / kind parameters that pick a branch. |
| **External** | 4 | Units share a format, protocol, device or outside API that none of them owns, and each one handles it directly. | Many units build calls to the same outside client or parse the same file format themselves. |
| **Common (global)** | 2 | Units read **and write** the same shared mutable state. | Mutable module-level variables or singletons written from many places. |
| **Content** | 0 | One unit reaches into another's internals or changes its private state or code. | Access to private fields from outside; monkey-patching; reflection into internals; relying on another unit's internal ordering. |

More forms to flag. Score each one with the closest classic type:

- **Temporal** — calls must happen in a hidden order (`init()` before `use()` with no guard). Score like control (5). If shared state is the only thing that enforces the order, score like common (2).
- **Cycle, run time** — A imports B and B imports A, directly or through a chain, and the imports are live when the code runs. Score 3. A cycle across package or service boundaries is red (−1).
- **Cycle, type only** — the loop exists only through type imports that the build removes. Score 3, +1 because nothing loops at run time, which gives 4 (yellow).
- **Cycle between folders or layers** — no single file loops, but folder A depends on B and B depends on A. Score 3. Use this score when the minority direction pulls in real logic. When it pulls in only types or small pure helpers, add +1, which gives 4.
- **Change coupling** — files that change together again and again in version history, with no import between them. This usually means a rule is copied in both places. Score 4 (like external), −1 when both files are hotspots. Version-history evidence is needed.

**Shared state is common coupling only when many units write it.** Treat state as **encapsulated module state** (score 8) when all of these are true:

- It sits at module level, but only its own module writes it.
- Every other unit goes through that module's functions.
- The sharing is deliberate (for example, one process-wide client, one shared rate limiter, or a cache with a single owner).

Score it as common (2) only when other units write it directly, or when callers must know about it.

### Cohesion types (worst → best)

| Type | Score | What it looks like | Typical signals |
|---|---|---|---|
| **Coincidental** | 0 | Parts share a unit for no reason. | Grab-bag files (`utils`, `helpers`, `misc`, `common`) of unrelated functions. |
| **Logical** | 2 | Parts do the same *kind* of thing for unrelated purposes; a flag picks one. | One function with a big switch on "kind"; one file of every unrelated validator. |
| **Temporal** | 4 | Parts are grouped because they run at the same time. | `startup()` / `cleanup()` that touches many unrelated subsystems. |
| **Procedural** | 5 | Parts run in a fixed order, or on the same screen or request, but work on different data. | A long routine or a large UI component where each section serves a different concern. |
| **Communicational** | 6 | Parts work on the same data but do different jobs with it. | A class or component whose sections all use one record but produce unrelated outputs. |
| **Sequential** | 8 | One part's output is the next part's input. | A clean pipeline: parse → transform → format. |
| **Functional** | 10 | Every part serves one well-defined job. | A unit you can describe in one sentence with no "and". |

### Score adjustments

Start from the type score, then adjust by at most ±1, and say why:

- **−1** when the problem is wide: many dependents, it crosses a package or service boundary, or it sits on a change hotspot.
- **+1** when it is contained: private to one small file, type-only, test-only, generated code, or a documented, deliberate adapter.

An adjustment never moves red into green or green into red. If it seems it should, re-classify the type instead.

## Scripts

Both scripts are optional. They live in this skill's `scripts/` folder. `SKILL_DIR` below means the folder that holds this skill's `SKILL.md`. They need Python 3.8+ and the standard library only, and they are read-only: they write nothing except the file you pass to `--json`. `-I` runs Python in isolated mode, so files in the reviewed repo cannot change how a script behaves.

### `signals.py`: list where to look

```bash
# 1. First pass: everything, 25 rows per section, full results saved as JSON.
python3 -I SKILL_DIR/scripts/signals.py <repo-or-package> --top 25 --json <scratch-folder>/signals.json

# 2. Focus on a few sections.
python3 -I SKILL_DIR/scripts/signals.py <path> --only cycles_runtime,folders_both_ways,cochange_without_import

# 3. Folders as nodes (good for Go, or to see cycles between folders).
python3 -I SKILL_DIR/scripts/signals.py <path> --unit dir

# 4. The repo documents a layer order (high to low): list imports that go upward.
python3 -I SKILL_DIR/scripts/signals.py <path> --layers "ui>features>services>core"

# All options and their defaults:
python3 -I SKILL_DIR/scripts/signals.py --help
```

| Option | Use it when |
|---|---|
| `--top N` | You want more or fewer rows per section in the printed summary (default 25). The JSON file always has every row. |
| `--only a,b` | You need only some sections. Section names are listed in the table below. |
| `--json PATH` | You want to search or count results later without re-running the scan. |
| `--unit file\|dir` | `file` (default) for file-level findings; `dir` for folder-level cycles and for Go packages. |
| `--layers A>B>C` | The repo states which folders may depend on which. Imports from a lower folder to a higher one go to `upward_imports`. |
| `--folder-depth N` | Folder results group at the wrong level. By default the script uses the level just below the folder that holds most of the files (for example `src/`); `0` means the top level. |
| `--exclude GLOB` | You need to skip generated code, fixtures or vendored copies the default skip list misses. You can repeat it. |
| `--include-tests` | You also want test files counted (they are skipped by default). |
| `--commits N` | You want to read more or less history (default 500 recent commits). |
| `--max-commit-files N` | Big commits make co-change results noisy. Commits touching more than N files (default 20) do not count toward pairs. |

**Reading the output.** Each section prints one JSON object per row. Use the rows as a reading list, not as findings: open the cited files, then judge. If the root has no git history, the history sections say so and everything else still works.

The script finds the import graph for JavaScript/TypeScript (including path aliases from `tsconfig`/`jsconfig`, dynamic imports and `new URL(...)` workers), Python, Java, Kotlin and Go. It reports these sections:

| Section | Points to |
|---|---|
| `fan_in`, `fan_out`, `largest`, `most_declarations` | Where to sample; large units with many jobs |
| `cycles_runtime`, `cycles_type_only` | Cycles, already split by kind |
| `folders_both_ways`, `upward_imports` | Folders that depend on each other; the minority direction is usually the misplaced code |
| `unused_candidates` | Files with no importer (with places that mention the name, to catch dynamic loading) |
| `module_mutable_state` | Candidates for common coupling or encapsulated state |
| `flag_parameters` | Candidates for control coupling or logical cohesion |
| `grab_bag_names` | Candidates for coincidental cohesion |
| `external_spread` | Outside dependencies used directly by many files (external coupling) |
| `churn`, `cochange_without_import` | Hotspots; change coupling |

**Blind spots.** Every signal only tells you where to read:

- Imports are found by pattern matching, not by the compiler. Unusual syntax, generated code and loading by string name (plugins, reflection, dependency-injection config) can be missed.
- In Java, Kotlin and Go, units in the same package need no import, so fan-in is undercounted and unused-file detection is off.
- In a **library**, public modules often have no internal importer. "Unused" there may mean "public API".
- Co-change pairs are noisy around large sweeps. The script skips big commits, but read the commit messages before you trust a pair.
- A boolean parameter in a UI component prop or a constructor option is often fine. Only flags that pick between different behaviors count.

### `check_report.py`: check a report file

It finds broken tables, tags and headings in an HTML or Markdown report before you hand it over.

```bash
python3 -I SKILL_DIR/scripts/check_report.py report.html --require "Leave alone,Limits"
python3 -I SKILL_DIR/scripts/check_report.py report.md   --require "Leave alone,Limits"
python3 -I SKILL_DIR/scripts/check_report.py --help
```

| Option | Use it when |
|---|---|
| `--require a,b` | Each word must appear in some heading. Pass the section names your report uses. |
| `--forbid a,b` | You want a different list of banned phrases. The default list holds common method labels. Passing this option replaces the list. |
| `--min-answer-words N` | You need a different minimum for the text before the first section heading (default 20). Set `0` to skip this check. |

The script detects HTML or Markdown from the file. HTML checks are unbalanced tags, duplicate ids, table rows with the wrong number of cells (`colspan` counts), empty headings, images without alt text and empty links. Markdown checks are table rows with the wrong number of columns (code blocks are ignored). Both formats are also checked for the required headings, banned phrases, and an opening answer.

Each problem prints as a `FAIL` line with its line number. The script exits with `0` when the report passes and `1` when it does not. Fix every `FAIL`, then run it again until it prints `OK`.

### Testing the scripts

If you change either script, run its tests first. They use the standard library only, run in about two seconds, and build their sample projects in a temp folder. The git-history tests skip themselves when git is not installed.

```bash
python3 -I -m unittest discover -s SKILL_DIR/scripts/tests -t SKILL_DIR/scripts/tests

# Same tests, plus line coverage per script and the uncovered line numbers.
# Exits 1 if a test fails, 2 if coverage is below --fail-under.
python3 -I SKILL_DIR/scripts/tests/coverage_report.py --fail-under 99
```

The coverage runner uses the standard library only. It runs the command-line tests inside its own process, so their lines count too. The only lines it cannot see are each script's final `sys.exit(main())` line, which runs only when the script is started directly. The normal test run covers that line.
