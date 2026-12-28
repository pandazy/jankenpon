# Background: how and why coupling-cohesion-review was built

This note records where the skill came from, which ideas shaped it, and the choices made along the way. You don't need it to run the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

**Sections 1 to 6 describe versions up to 2.1.2.** Version 3.0.0 (section 7) removed the types, scores and colors from the main file. They are now in `types-and-scripts.md`, with the script manual. Section 8 describes version 3.1.0 and says which outside sources have been read since.

Built on 2026-11-09 in one working session. This note was written on 2026-11-23 from that session's record and from the two sessions that used it afterwards. Where the record doesn't say *why* something was chosen, the note says the reason is reconstructed.

---

## 1. How it started

Two weeks earlier, during routine coding work, the requester set a priority: **prioritize coupling and cohesion of functionality over syntactic beauty.** The skill turns that priority into a repeatable review.

The request asked for a skill that would:

- go through a codebase and list its couplings and cohesions, each sorted into its proper classic type and scored;
- color each score: **green** near the best end, **yellow** around the middle, **red** near or at the worst end;
- give practical fixes for red items;
- check green items for **over-engineering**, preferring KISS and Occam's Razor over extreme decoupling unless the principles don't conflict, and give cheaper, practical advice when they do;
- be generic, business-agnostic and free of IP problems;
- write its report by two companion skills: `/evidence-driven-reasoning` and `/crystal-clear`.

---

## 2. Sources and what each one contributed

Grades: **Read** means the source was opened during the building session. **Given** means the requester supplied it but it wasn't opened. **Not cited** means the idea matches classic literature that the session didn't name. Those attributions were added in this note, from memory. Section 8 has the later check against the originals, and corrects some of them.

| Source | Grade | What it gave the skill |
|---|---|---|
| **The classic coupling and cohesion types** from structured design: coupling ordered best to worst as none/message, data, stamp, control, external, common, content; cohesion ordered worst to best as coincidental, logical, temporal, procedural, communicational, sequential, functional. Usually traced to Stevens, Myers & Constantine (1974), Myers (1978) and Yourdon & Constantine (1979). | Given as a public tutorial page summarizing the types; not opened. Classic origins: not cited. | The **two type scales** and their order. Hard rule 4 requires every definition in the skill's own words, with nothing pasted from articles, books or courses, so the vocabulary is used and no text is copied. |
| **evidence-driven-reasoning** (companion skill) | Read | The evidence grades (reproduced, strong, weak, guess), the rule that a red finding must rest on code that was read, and the "suspected, with the check that would settle it" handling in Limits. |
| **crystal-clear** (companion skill) | Read | The report style: answer first, short sentences, one term per idea, each term defined on first use, and no headings that name the writing method. `check_report.py` enforces the last two. |
| `/coding-principles` (companion skill) | Read | KISS, Occam's Razor and fitting into existing code. These drive the over-engineering check and the "cheapest fix that reaches yellow" rule. |
| **Change coupling from version history.** Files that change together with no import between them (logical coupling, as in Gall et al., 1998); change hotspots. | Not cited | The **change coupling** form and the `churn` and `cochange_without_import` signals. |
| **Acyclic dependencies.** Dependency cycles between units or layers make them hard to change on their own (Martin's package principles). | Not cited | The **cycle** forms, scored by kind (run-time, type-only, between folders), and the `--layers` check for upward imports. |
| **Code smells such as Speculative Generality and Middle Man** (Fowler, *Refactoring*) | Not cited | The **over-engineering signs**: single-use abstraction, pass-through layers, speculative generality, unused flexibility, mapping chains, confetti modules, and a message bus inside one process. |
| **The first trial review** (section 6) | Observed | Five rules the first draft lacked: encapsulated module state vs. global state; cycles between folders or layers; type-only cycles; an unused-code section; and the blind spots of text-based import scanning. |

---

## 3. Trade-off decisions

The decisions below are visible in the skill text. Their reasons come from the session record where it has them, and are otherwise reconstructed (marked *reconstructed*).

| Decision | Chosen | Given up | Why |
|---|---|---|---|
| Scope of the output | A report; read-only | Refactoring during review | Reporting keeps the review neutral, and fixes become separate, reviewable work. The second trial did exactly that: its findings became a separate cleanup plan. |
| Score scale | Every type has a fixed score from 0 to 10; green 7–10, yellow 4–6, red 0–3 | Free-form judgement | It turns the requester's three colors into a rule two reviewers would apply the same way. *Reconstructed:* a number allows a small, bounded adjustment, and a color alone doesn't. |
| Adjustments | ±1 at most, with a reason: −1 when the problem is wide, +1 when it is contained; an adjustment never flips red and green | Context-heavy rescoring | It keeps the type as the main signal. If an adjustment seems to need more, the type is wrong and gets re-classified. |
| One type per finding | The worst type that clearly applies, with the other mentioned | Multiple labels | It keeps the scorecard countable, and one design problem stays one finding. |
| Shared state | Encapsulated module state (one writer, used through its functions, shared on purpose) scores 8; common coupling (many writers) scores 2 | Treating all module-level state as global | The first trial showed the difference. A deliberate single-owner cache isn't the same risk as state that many units write. |
| Cycles | Run-time cycles score 3 (red), type-only cycles 4 (yellow), and cycles across package or service boundaries 2 | One cycle rule | Cycles that exist only in types cost less, and cycles across deploy boundaries cost more. The first trial needed the distinction. |
| Red fixes | The **cheapest** fix that reaches at least yellow, with cost and risk; moving or deleting code preferred over adding layers | The theoretically best design | This is the requester's practicality requirement. The second trial's cleanup followed it: move or delete only, no new interfaces, layers or folders. |
| Over-engineering | Green items are checked; a 🟢⚠ mark when the structure costs more now than it buys now; the skill's own fixes are checked too | Rewarding maximum decoupling | KISS and Occam's Razor win when they conflict with a purer score, as the requester asked. |
| Evidence | A red finding must rest on code that was read; a script row, a name or a count alone can't make something red | Script verdicts | Signals mislead. In the first trial, two false positives came from imports inside comments and from `new URL(...)` loaders. |
| Scripts | Two optional scripts, standard library only, read-only, with tests and line coverage | No tooling, or a third-party analyzer | The scripts written during the first trial turned out to be reusable. The two generic ones were kept and the two project-specific ones dropped. Standard library only means they run anywhere without installs. |
| Signal scanner scope | Import graphs for JS/TS, Python, Java, Kotlin and Go by pattern matching, with blind spots listed | A compiler-grade parser per language | Pattern matching works without builds or installs. Its limits (dynamic loading, same-package imports, public API that looks unused) are stated, and every row counts as weak evidence. |
| Report checker | Fails on broken structure (tags, ids, table cells), missing sections, method-naming labels and a missing opening answer | Trusting the writer | It enforces the crystal-clear and structure rules mechanically. It replaced a first-trial checker that needed an extra JavaScript install. |
| Tests | Deliberate breaks to prove the tests can fail; line coverage measured with a standard-library runner | Coverage numbers alone | Every deliberate break was caught. Measuring coverage also found unreachable code, which was removed, and untested logic, which got 7 new tests. |
| Wording | Business-agnostic and context-agnostic; units described by role; no copied definitions | Domain examples | The requester asked for it twice. Hard rules 2–4 make it part of the skill, not just its style. |

---

## 4. The reasoning behind the method

1. **Name the shape, then judge it.** Each notable coupling or cohesion gets one classic type, and the type sets a fixed score. Judgement is limited to one small, explained adjustment.
2. **Signals point, reading decides.** The scanner finds where to look: imports, cycles, shared state, flag parameters, files that change together. Only code that has been read can make a finding red.
3. **Fix cheaply, not perfectly.** A red item needs the smallest fix that reaches yellow, preferably by moving or deleting code. Adding structure is the last resort.
4. **The best end has a price.** Very low coupling and very high cohesion can cost more files, more layers and more concepts than they save. The over-engineering check weighs what a structure buys now against what it costs now, and simplicity wins ties.
5. **The report is for a reader.** Answer first, plain words and a scorecard, with every finding tied to `file:line` and an evidence grade. Limits say what wasn't read.

---

## 5. How it was checked when built

- **First trial and its five gaps:** the first trial (section 6) exposed five gaps in the draft, and the skill was revised to close them.
- **Scripts generalized:** the trial's scripts were reworked into a language-neutral scanner with per-language import rules, and into a standard-library report checker.
- **Scanner checked on real and sample code:**
  - it reproduced the first trial's findings without the two false positives;
  - it found a real three-module cycle in Python's built-in `email` package;
  - it handled small Java, Kotlin and Go sample projects.
- **Unit tests:** 39 tests were written, then 46 once coverage was measured. Six deliberate breaks each made at least one test fail.
- **Coverage:** line coverage went from 95.9% to 99.7%. The only lines not covered are the two `sys.exit(main())` entry points.
- **Usage docs:** `SKILL.md` was updated with every option, how to read the output, and how to run the tests.

---

## 6. How it was used, and what that use showed

- **First trial (2026-11-09):** a TypeScript web front end of about 460 files and 92,000 lines.
  - It found three red items: a missing shared service, so several UI files built the same API calls themselves; filter rules copied in two places, which the version history showed changing together; and a service importing from the UI layer.
  - It also found six yellow items, two over-engineered items, and about 2,000 lines of unused code.
  - Running it exposed the five gaps listed in section 2.
- **Second trial (2026-11-17):** a TypeScript background service of 40 files.
  - No red items, with ten yellow ones in all. Examples: copied default values, a contract between processes written out in three places, two folders importing each other, and one file that nearly every feature edited.
  - It found two over-engineered items: an interface never used as a type, and a function called only by tests.
  - The findings became a refactoring plan whose ground rule came straight from the skill: behaviour unchanged, move or delete code only, one commit per item. It landed as 14 small commits.
- **Ongoing:** the `/github-dev-squad` workflow (and its specific version) runs this review after each group of tasks. The `/performance-review` skill then checks each suggestion for its performance cost, so a structural fix doesn't quietly slow a hot path. Performance-review also borrows this skill's coupling vocabulary.

Ideas for later, none of them decided:

- a worked example in `SKILL.md`;
- an optional HTML report template;
- re-checking the classic-literature attributions in section 2 against the original sources (done for 3.1.0, section 8).

---

## 7. Version 3.0.0: shorter, and aimed at what reviews miss

**Why.** Fresh agents reviewed three projects with and without version 2.1.2. A strong model did slightly better without the skill, for fewer tokens and words. A small model made fewer false claims with it, but its reviews were not better overall. The scorers said the score tables cost reading time. The rework cut the main file from about 4,150 to about 1,640 words.

**What the test reviews taught:**

| Seen in the reviews | What it became |
|---|---|
| Copied rules, facts spread over files, hidden call orders and text formats, state with two owners, rules in the wiring, needless layers: the problems that some reviews missed | The six places of step 2 |
| The best reviews tied each fix to a coming change and said what can wait | Step 4 |
| Behaviour called wrong although an existing test expects it | "When a document and a test disagree ... ask which one is right" |
| A stopgap recommended first | Rule 4, "call it one, and recommend the real fix first" |
| The first wording turned a review of a whole project into a bug hunt: 4 of 12 known structure problems in full, against 9 without the skill | The last lines of rule 2, the one-sentence job of each part at the start of step 2, and "Bugs seen on the way" |
| A business rule missed in a helpers file, an untyped record shared by several files | Places 3 and 5 |

No new research was done for this version.

**Results.** Known problems described in full. "First" and "second" are the two wordings of 3.0.0 that were tested. Only large effects count, so never quote these as rates.

| Target | Known | None | 2.1.2 | 3.0.0 | Wording | Blind order |
|---|---|---|---|---|---|---|
| Background service, strong model | 12 | 9 | 8 | 7, 5 | second | 3.0.0, 3.0.0, none, 2.1.2 |
| Order service, strong model, two runs each | 10 | 10, 10 | 10, 9 | 9, 8 | first | none, none, 3.0.0, 3.0.0, 2.1.2, 2.1.2 |
| Small change, strong model | 6 | 6 | 6 | 6 | first | none, 3.0.0, 2.1.2 |
| Unseen change, strong model, two runs each | 12 | 6, 6 | 7, 6 | 6, 6 | second | none, 2.1.2, none, 3.0.0, then 3.0.0 and 2.1.2 in either order (two scorers) |
| Background service, small model | 12 | 8 | 9 | 6 | second | 3.0.0, none, 2.1.2 |
| Order service, small model | 10 | 8 | 6 | 9 | first | 3.0.0, none, 2.1.2 |
| Small change, small model | 6 | 6 | 6 | 5 | first | 2.1.2, none, 3.0.0 |
| Unseen change, small model | 12 | 4 | 3 | 4 | second | 3.0.0, none, 2.1.2 |

- **Background service:** 3.0.0 ranked first there although it covered fewer known problems, because it found more real problems outside the key (10 and 11, against 6 without the skill and 4 with 2.1.2).
- **Unseen change:** built by an agent that had not seen the skill, and reviewed after the text was frozen. All strong-model reviews found the same three blockers. The 3.0.0 ones also blocked the merge on one or two items that the key lets wait. No review mentioned the five older problems in the surrounding code.
- **Cost against no skill,** summed over one average review per target. Strong model: 12% more tokens, 26% more time, 7% more words (2.1.2: 12%, 19%, 28%). Small model: 14% more tokens, 24% more time, 27% fewer words (2.1.2: 19%, 48%, 7% fewer).

**Limits.**

- The first three targets shaped the text, so their results may flatter 3.0.0. The unseen change is the fairer test. There 3.0.0 was clearly better on the small model only.
- The order service and the small change were not run again with the second wording.
- Untested: "and no document settles it" in step 4, added after a small-model review asked a question that the README answers.
- The description was not tested for when it starts the skill.

**Open.** On a strong model the skill is not proven better than no skill. It covers fewer known problems of a whole project and finds more live faults, which may or may not be what the caller wants.

---

## 8. Version 3.1.0: the sources read, and one gap closed

**Why.** The old sources were cited from memory, so nobody knew whether version 3.0.0 had lost something by dropping them. On 2026-12-27 they were opened, and 2.1.2 and 3.0.0 reviewed the same new project.

**What was read.**

| Source | Read | What it says about this skill |
|---|---|---|
| Stevens, Myers, Constantine, "Structured design", 1974 | Most of it | The type scales are judgement, not measurement. The well-known list of six coupling types is not in this paper; it comes from Myers. |
| Yourdon, Constantine, *Structured Design* | The coupling and cohesion chapters | Same: the order of the types is not measured, and the numbers should not be added or subtracted. |
| Myers, *Composite/Structured Design*, 1978 | Search snippets only | Not a basis for any rule. |
| Parnas, "On the criteria to be used in decomposing systems into modules", 1972 | In full | Give each decision that may change one home. |
| Page-Jones on connascence, 1992 | In full | It has no scale of strength, degree and locality, although it is often cited for one. |
| Martin, three articles on package principles | In full | Origin of the rule against dependency cycles. An argument, not a measurement. |
| Metz, "The Wrong Abstraction", 2016 | In full | Shared code that gets a parameter for each new caller: put it back into the callers, then share what is really the same. |
| Fowler, several short articles and one book chapter; Beck, a 2009 essay | In full | Passing a whole record is often right. A flag is fine when the caller only passes on a value it already holds, and wrong when the caller writes a constant. An event that the sender counts on is a hidden call. |
| Ousterhout, *A Philosophy of Software Design*; Khononov, coupling.dev | The open parts only, not the books | Pieces that are understood only together belong together. |
| Card, Page, McGarry, "Criteria for software modularization", 1985 | In full | Modules with one job had fewer faults, but the link was no longer significant once the programmer was taken into account. |
| Gall and others, 1998 | In full | Files that change together can show a hidden link. |
| Juergens and others, "Do Code Clones Matter?", 2009 | Most of it | 107 of 203 copies that had become different by accident were faults, but most differences were deliberate. |
| Studies of smells, class metrics and cycles (about a dozen) | Parts or abstracts only | The link with faults comes partly or wholly from the size of the code. None shows that repairing structure lowers the number of faults. |

The scores from 0 to 10 in `types-and-scripts.md` are this skill's own. Yourdon and Constantine offer numbers for cohesion, but different ones, and say that no data supports more than a ranking.

**Old against short.** A new back-office project with 10 planted problems and 6 harmless look-alikes, two runs for each version and model.

- Strong model: both versions found all 10. 3.0.0 found more real problems outside the key (8 and 8, against 4 and 6) in fewer words, and took the first two places in a blind order.
- Small model: 7 and 6 in full with 3.0.0, 5 and 7 with 2.1.2. Both 2.1.2 reviews suggested a later split of two harmless pieces; no 3.0.0 review did.
- None of the 13 ideas that 3.0.0 had dropped was worth restoring.

**The gap.** A second new project, a small studio program with 4 planted problems and 5 traps, was built from what the sources warn about. The strong model had everything right with 3.0.0. The small model did not take apart a function whose four callers each pass their own flags (0 of 3 runs). One run even defended it with the skill's own words, "a flag that both callers understand".

**What changed.**

| Change | Reason | Small model, full or right advice |
|---|---|---|
| Place 6: a function whose callers each pass their own fixed flags | The gap above; Metz | 2 of 2, before 0 of 3 |
| Place 6: one job cut into small pieces | The "and" test only pushes towards splitting; Ousterhout | 1 of 2, before 0 of 3 (weak) |
| Place 3: an event with one listener whose work the sender counts on | Missed or half explained in the first project; Fowler | 1 of 2, before 0 of 2 |
| "a flag that both callers understand" is now "a flag that passes on a choice somebody made" | The old words protected the wrong case; Fowler | - |
| Step 2: "even when no result is wrong today: the next change pays for them" | The old words contradicted rule 2. The sentence itself must stay: it keeps a review of a whole project from turning into a bug hunt (section 7) | - |

**What was tried and rejected.** A first draft was almost twice as long and put the new text into places 1 and 3 and the start of step 2. It closed the gap too (3 of 3), but both small-model reviews of the first project then missed a job split over eight tiny files, which all four earlier ones had found. So keep additions here short, and test them on a project they were not written for.

**Checked for losses** with the final text: the strong model again found everything on both new projects (one run each) and left the traps alone; on the order service of section 7, two small-model runs did no worse than a fresh run with 3.0.0.

**Limits.** One to three runs per case, so only large effects count. The reviews of the final text were compared with the keys by the person who wrote it, not blind. The studio program shaped the wording.

**Open.** The small model still does not see that a short file holds two unrelated jobs, and calls the cut-up packing code harmless although it already gives a wrong result. On a strong model the new sentences change nothing.

---

## 9. Version 3.1.1: one sentence made clear

The time log section ended with "In a report file, leave them out." In tests of `/logic-gap-review`, which has the same sentence, a small model then left the two lines out of the chat as well, in six of six runs. The sentence now says to write both lines in the chat even when the report goes into a file. Two runs of `/logic-gap-review` with the new sentence wrote both lines. It was not tested in this skill. Nothing else changed.

---

## 10. Version 3.1.2: the history works through a symlink

`signals.py` crashed while it read the change history, in two cases: the project was opened through a symlink, which is the default for temporary folders on macOS, or no commit touched a known file. Git now gives the paths relative to the opened folder (`git log --relative`), so the script no longer compares real paths with the path that the user gave. An empty history stays an empty list.

Two other fixes were tried and dropped. Looking up the real path of every file mixed up a file and a symlink to it in the same project. Correcting only the path of the repository failed when the symlink pointed to a subfolder. There is a test for each case. All 49 tests pass with a normal temporary folder and with one behind a symlink. Nothing else changed.
