# Background: how and why logic-gap-review was built

This note records where the skill came from, which sources shaped it, and the choices made along the way. You don't need it to run the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2026-11-18 in one working session, then tried on two real reviews.

---

## 1. How it started

The first question was: "Is there a universal principle for checking that code's logic stays within its proper boundary?" The first answer used contracts (preconditions, postconditions, invariants): state the contract, then test its edges. The requester then narrowed the question. They didn't want spec-first verification. They wanted to **start from the logic the code already contains, find the branches it never wrote, and push inputs into them until a bug shows up**.

That shift set the shape of the skill:

- **Input:** the code itself (its conditions, operations and data flow). A spec is not required.
- **Output:** a list of loopholes. The requester said the list feeds other work (fixes, false-negative triage, escalation), and that this work is **not** part of the skill.

---

## 2. Sources and what each one contributed

Evidence grades follow the skill's own scale. **Primary** means the source itself was read during the session. **Secondary** means it was read through a summary. **Recalled** means it was cited from memory and not re-read. Treat recalled authors and years as leads to check. The table shows what the first version took from each source. The sources were opened again on 2026-12-27; the grades below are from that day, and section 8 lists what the notes had wrong.

| Source | Grade | What it gave the skill |
|---|---|---|
| **Rice's theorem**: no algorithm decides any non-trivial behavioural property for every program | Recalled (standard result) | No tool can verify logic for all programs, so the skill is a **method with graded evidence**, not a verifier. It is also why the skill keeps **Suspected** and **Limits** sections: some gaps can't be closed and have to be named. |
| **Hoare logic** `{P} C {Q}` and **Design by Contract** | Recalled | The first framing: correctness is relative to a stated contract. The requester moved away from spec-first work, so this survives only as the **oracle problem**. Code alone can't tell a correct result from a consistently wrong one, so every loophole must name a bad outcome (categories C1–C10). |
| **McCabe, "A Complexity Measure"**, IEEE Transactions on Software Engineering, December 1976 | **Primary** (most of it read) | The requester pointed out that McCabe's work also proposes a way to explore paths. It gave the skill **cyclomatic complexity** `v(G)`: the number of independent paths, which is the decision count plus one. |
| **Watson & McCabe, *Structured Testing: A Testing Methodology Using the Cyclomatic Complexity Metric*, NIST Special Publication 500-235**, September 1996 | **Primary** (text extracted and read) | The most direct influence. The section numbers below are this report's. |
| **Domain testing** (White & Cohen, 1980) | Read in part, through the 1978 report behind the paper (White, Cohen & Chandrasekaran); the paper itself was not reachable | Each path has an input domain bounded by its conditions. Test ON points (on the border) and OFF points (just across it). This became Step 3.2, **boundary values**. |
| **Boundary-value analysis and equivalence partitioning** (popularized by Myers, *The Art of Software Testing*, 1979) | Recalled (not reachable) | The practical form of domain testing. The **gaps and overlaps** check (Step 3.1) was added next to it as a reading habit; the domain testing report does not contain it. |
| **MC/DC** (Chilenski & Miller, 1994) | Abstract only; the NASA tutorial on it (Hayhurst and others, 2001) was read in part | Show that each part of a compound condition can change the result on its own (Step 3.3). |
| **Data-flow testing** (Rapps & Weyuker, 1985) | Read, as the 1981 report behind the paper; the paper itself was not reachable | Cover each definition-to-use path. This became Step 3.5 and the script's `maybe-unassigned` check. It caught the worked example's bug independently of the path methods. |
| **Mutation testing** (DeMillo, Lipton & Sayward, 1978); **symbolic execution** (King, 1976); **fuzzing** (Miller et al., 1990); **property-based testing** (QuickCheck, Claessen & Hughes, 2000); **metamorphic testing** (Chen et al., 1998) | Recalled | Considered and **left out** of the procedure (see section 4). They remain good next steps for whoever acts on the loophole list. |
| `/evidence-driven-reasoning` and `/coupling-cohesion-review` (companion skills) | Read | The evidence grades, the "suspected, not red" rule, the answer-first report, and the shape of the two stdlib scripts with their tests and coverage runner. |
| **Practitioner experience** | Guess (no source) | The hidden-branch checklist (division, lookup, parse, NaN, timeout…), JavaScript coercion (the requester's own `'undefined'` example) and **sibling comparison**. No paper was used for these, and the skill doesn't claim one. |

### What the primary source changed

Reading the primary source confirmed four claims and added three ideas:

- **§5.1:** the criterion is to "test a basis set of paths". The source also says it "is not a procedure to identify test cases or generate test data inputs". That is why path coverage alone isn't enough, and why the skill adds boundary values, gaps and data flow.
- **§5.2:** structured testing "subsumes branch and statement coverage", and the minimum number of tests is exactly `v(G)`. This corrected an earlier mistake in the session (see section 3).
- **§5.4:** in the "count" example, tests with full branch coverage miss the bug, and any basis set finds it. This is the case for basis paths over plain branch coverage.
- **§5.7:** for critical software, "give special attention to testing the boundary values of all data, particularly decision predicates, along that path". The original author recommends combining basis paths with boundary values, which is the core of Step 3.
- **§2.5:** a complexity limit of 10, with up to 15 under extra safeguards. This became Step 1's "above 10 is a common warning line".
- **§9.1:** *actual* vs *realizable* complexity. When no input can reach a path, it signals a control dependency, and deciding reachability in general is undecidable. This became Step 3.4's "a path no input can take is a finding", and part of why reachability needs human judgement (Step 4).
- **§6.2–6.5:** the baseline method (start from a typical path, flip one decision at a time), and filling gaps after functional tests. This shaped how Step 3.4 builds basis paths.

---

## 3. A correction that shaped the method

The worked example (a function with `if size < 5 … elif size > 5 …` and no `else`) was first used to argue that "coverage misses `size == 5`". Checking it more carefully showed that claim held for **statement** coverage only. Branch coverage, and basis paths with it, must take the implicit "neither" edge, so they do find the bug. NIST §5.2 confirmed this.

The correction split "missing branches" into three kinds. That split is the reason for several parts of the skill:

| Kind | Example | Seen by branch coverage or basis paths? |
|---|---|---|
| Untested branch that was written | an `except` block no test reaches | Yes |
| Implicit fall-through | `if/elif` with no `else` | Yes |
| **Missing condition** | NaN never considered; a rule never coded | **No.** No structural method sees code that doesn't exist |

The third row is why the skill has the hidden-branch checklist, sibling comparison and the error-path review, and why its Limits always name what reading alone can't close.

---

## 4. Trade-off decisions

| Decision | Chosen | Given up | Why |
|---|---|---|---|
| Scope of the output | A graded list of loopholes; read-only | Fixing, triage, escalation | The requester defined the list as input to other work. Keeping fixes out keeps the review honest: it reports, it doesn't change code. |
| Reachability | Required before severity; blocked cases go to **Dismissed** with the blocking check | A shorter list | Without reachability, every unchecked `if` is a "bug" and the list is noise. The Dismissed list is kept because it shows protection that rests on one check, which helps false-negative triage. |
| Evidence vs status | Critical and high need strong or reproduced evidence; weak means medium at most; a guess can only be suspected (capped at medium) | Faster ratings | The rule stops a pattern match from being escalated as a critical bug. The checker script enforces it. |
| Reproduction | Local only, with harmless markers for injection | Confirming against real systems | Safety. The cost: in both trials some items stayed *strong* and couldn't be *reproduced*. That is acceptable, because the gap is stated. |
| Techniques in the procedure | Gaps and overlaps, boundary values, MC/DC, basis paths, data flow, hidden branches, neighbours (siblings, contracts, design, users), error paths: all done by reading | Mutation testing, fuzzing, symbolic execution, property-based testing | Those need tooling, harnesses or long runs. The skill stays a reading method that works in any repo, and heavy tools belong to whoever acts on the list. |
| Consequence categories | Ten (C1–C10). The requester picked C1–C3; C4–C10 were proposed and the requester kept them all | A shorter list | Every loophole must name an outcome. The categories act as the oracle that code-only exploration lacks. |
| Severity | Four levels, adjusted by at most one level | Finer scales | The requester confirmed four levels fit their triage. Capping the adjustment keeps ratings comparable between reviews. |
| Script language support | Python exact (ast); JS/TS, Java, Kotlin and Go approximate (patterns), marked `approx` | A parser per language | Standard library only, no installs, runs anywhere. The approximation is labelled, and its rows count as weak evidence. |
| What the scripts detect | Seven node families | State-and-order, string/number `+`, most concurrency, and most error-path shapes (a wrong error in a catch, a throwing `finally`, an unread result, an unawaited promise) | These need semantic knowledge the scripts don't have. The skill says they must be found by reading. |
| Rank score | `(v(G) − 1) + 3 × sinks + 2 × sources + 0.5 × min(commits, 10) + fix commits` | A tuned or learned score | It is transparent and easy to argue with. It only orders the reading list and never sets severity. |
| Sinks | Flagged only when the argument looks built or variable | Flagging every call | Fewer false alarms. The cost, seen in a trial: a process spawned through a variable function wasn't flagged, and was found by reading. |
| Report format | JSON first; the Markdown tables are printed from the JSON | Writing the tables by hand | The tables and the machine-readable list can't drift apart. |
| Error paths checked (v1.2.0) | A hand-written table, one row per error and node, the fine rows included; not part of the JSON | A shorter report; a JSON field the checker validates | A study of automated-review findings that dev reviews had missed found the most common miss was an error caught but sent to the wrong branch (ESRCH vs EPERM, read error vs bad data, try blocks too wide). Showing every row, even the fine ones, makes a missing error visible. It is a working record, not loophole items, so the checker stays unchanged. |
| Neighbour comparison (v1.3.0) | Sibling comparison widened to four neighbours (siblings, the code's own contract, the design or plan, the code that uses the result), the whole file read, and a "Neighbours checked" list in the report | Sibling comparison as one technique among eight, with no output | The same study found that in about a third of the missed findings, the bug showed only next to something else: a twin path that re-checked a cancel, a `field?` that the validator required, a plan note the code ignored, or an engine that accepted what the validator rejected. Reviewers had the technique but looked at the changed lines alone. Listing each comparison, even the empty ones, shows that it was done. |
| Trigger inputs | Must be concrete values; the checker rejects descriptions | Easier writing | A trigger is what makes a loophole reproducible downstream. In both trials the checker rejected vague triggers in the reviewer's own list. |
| Wording | No product, business, vendor, credential-format, institution or person names in `SKILL.md` or the scripts | Credit inside the skill itself | The requester asked for neutral wording. Credit and history live in this note. |
| Public inputs (v1.3.0) | A public function is an entry point; a caller that doesn't send a value today is not a blocking check; such a case is still listed, and may be rated one level lower | Dismissing cases that no current caller can produce | The same study found a public method that recorded an empty value as shown, so the next real value posted twice. The only caller always sent a non-empty value, so the review had treated the case as unreachable. The next caller has no such promise. |
| Description length | Short `description` front matter | A fuller description | The skill packaging format limits the description to 1,024 characters. |

---

## 5. The reasoning behind the method

The skill is one idea applied in layers:

1. **Every condition splits the input space into regions.** Bugs gather on the edges of regions, in the gaps between them, and in branches hidden inside operations. Steps 2–3 enumerate all three on purpose.
2. **No single technique sees everything, so they are layered.** Basis paths choose *which paths*. Boundary values, domain testing and MC/DC choose *which values* on each path. Data flow checks *how values travel*. The hidden-branch checklist and sibling comparison look for *conditions that were never written*. Each layer covers a blind spot of the one before. The worked example shows it: four techniques each catch the `size == 5` bug, and only the checklist catches the NaN case.
3. **Reaching a branch is not a bug.** A missing case becomes a loophole only when a real input can reach it (Step 4) and it leads to a named bad outcome (Step 5). This answers the oracle problem as far as reading can.
4. **Every claim carries its evidence.** The evidence grades, the status rules and the checker keep a guess from being reported as a fact, and turn "I couldn't confirm it" into a visible *Suspected* item instead of a silent omission.
5. **The limits are stated, not hidden.** Path explosion, the oracle problem and missing conditions can't be closed by reading code alone. The report's Limits section exists so readers know what wasn't checked.

---

## 6. What the first two trials taught

- **Review of a process-runner module (about 850 lines of TypeScript):** 8 loopholes, 2 suspected, 4 dismissed. The worst was a policy check that matched only the first word of a command line.
  - The rank script found 0 sinks, because processes were spawned through a variable function. That confirmed the "sinks only when the argument looks variable" blind spot.
  - The checker rejected 2 vague triggers in the reviewer's own list.
- **Review of a small UI change (5 files):** 0 loopholes, 3 suspected, 4 dismissed. Every open question depended on a backend the reviewer couldn't read.
  - This was the method working as intended: the skill reported "suspected, here is what would settle it" instead of guessing.

Things to consider next, none of them decided:

- detecting sinks called through a variable function;
- an optional mutation-testing hand-off for downstream fix work;
- a `meta.json`-driven HTML report renderer kept inside the skill.

---

## 7. Version 2.0.0: shorter, and aimed at what reviews miss

**Why.** Fresh agents were compared with and without version 1.3.2 on six pieces of code. On small targets a strong model found every known bug without the skill, so most of the text taught what the model already did. The rework cut the main file from about 5,500 to about 1,200 words. It kept the rules that change the result, and put the attention on five places where reviews had missed bugs: lives, error paths, guards that cannot decide, promises, and neighbours.

Sections 3 to 5 describe the older, longer procedure. The ideas still hold. The step numbers, the technique tables and the hidden-branch checklist are no longer in `SKILL.md`.

**Results** (one run per cell, so only large effects count; never quote them as rates):

| Code reviewed | Known bugs | None | 1.3.2 | 2.0.0 |
|---|---|---|---|---|
| Job runner, strong model | 7 | 7 | 7 | 7 |
| Hook, small model | 7 | 5 and a part | 6 | 6 |
| Cold-start module, small model | 8 | 8 | 7 | 8 |
| Large real change, strong model | 19 | 2 and a part | 2 | 4 |
| Second real change, unseen while writing, strong model | 8 | 1 | 1 | 0 |
| **Total** | **49** | **23 and two parts** | **23** | **25** |

- On the unseen change, 2.0.0 missed the one known bug that the other two found: a setting that is reported as changed but stays the same. It found more valid bugs that are not in the key (6, against 2 with 1.3.2 and 4 without a skill), and ran the most proofs.
- With clean code and a small model, claimed plus suspected items were 6 (none), 8 (1.3.2) and 5 (2.0.0).
- Over the same six reviews, tokens were 692,000 (none), 907,000 (1.3.2) and 830,000 (2.0.0). Added working time was 25, 42 and 29 minutes.
- No run on the two real changes made a false claim.

**Open.** The skill is not proven better than no skill. It gives the caller a fixed report shape and evidence grades, which other skills build on. All reviews missed most of the known bugs in the two real changes, so a clean list is not proof of clean code.

---

## 8. Version 2.0.1: the sources read, and one sentence made clear

**Why.** Most of the sources in section 2 had been cited from memory. On 2026-12-27 three readers opened them, together with studies of which bugs occur, what reviews miss and whether checklists help. Then 1.3.2 and 2.0.0 were compared again.

**Test.** Two invented projects with 30 planted bugs, both with their rules written in a README. Each version got seven full reviews: three by a strong model and four by a small one.

| Project | Planted bugs | 1.3.2 | 2.0.0 |
|---|---|---|---|
| Ferry office (Python), strong model, two runs each | 16 | 16, 16 | 16, 16 |
| Ferry office, small model, two runs each | 16 | 15, 16 | 14, 16 |
| Parcel lockers (JavaScript), strong model, one run each | 14 | 14 | 14 |
| Parcel lockers, small model, two runs each | 14 | 14, 14 | 14, 14 |

- 2.0.0 used 15% to 21% fewer tokens. The ferry reviews were also scored blind, with the same counts.
- The locker project held the kinds of bug that the readers thought the short text might miss: a claim from outside that is believed, a setting changed over old data, a check that refuses something valid, a record set before the action worked, an action that starts too late. No run missed one, so no rule was added.
- The sentence "Do that, but don't write it up" was suspected of hiding simple bugs from the report. It did not.

**The change.** The time log section ended with "In a report file, leave them out." In all six runs with a small model (four of these reviews and two shorter ones) the two lines were then missing from the chat as well. With "Write both lines in the chat even when the list goes into a file, and keep them out of that file", both of two runs wrote them. The other three review skills had the same sentence and got the same change.

**What the sources say about the choices here**

- Naming a few targets helps reviewers a lot; a checklist on top added nothing (Braz and others, 2022, two planted weaknesses in one change). This supports the five places instead of the long technique list.
- Reviews in one large project missed 95% of the "used after it ended" defects in the sample (Paul, Turzo & Bosu, 2021). This supports "Lives".
- "92% of failures come from bad error handling" is often quoted. It covers 48 catastrophic failures only; for the other failures in that study it was 25% (Yuan and others, 2014).
- Most of these studies measured people, not agents.

**What the older notes had wrong**

- Path counting does not treat `a && b || c` as one decision. McCabe and the NIST report both count each condition.
- "Gaps and overlaps" is not from domain testing. There the paths of a program split the input without gaps or overlaps.
- Data-flow testing is not about "assigned before use". Its idea is which value reaches which use, for example a value left over from an earlier round of a loop.
- "A path no input can take is a finding" is too strong. A loop with a fixed count has such paths and is fine. It is a finding when a promised rule is lost.
- "No structural method sees code that doesn't exist" is too absolute. Such methods can find it by luck, but nobody can rely on them.
- Checking the number of decision points against `v(G)` proves nothing when both come from the same list.
- Complexity is a weak sign of risk. In Basili & Perricone (1984), modules with errors were no more complex than the others. The ranking script only orders the reading.

**Open.** Both test projects had a README with exact rules, which makes bugs easier to find, and neither had a real history. On the two real changes in section 7 every version missed most of the known bugs.
