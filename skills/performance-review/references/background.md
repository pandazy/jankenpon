# Background: how and why performance-review was built

This note records where the skill came from, which ideas shaped it, and the choices made along the way. You don't need it to run the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

**Sections 1 to 6 describe versions up to 1.1.1.** Version 2.0.0 (section 7) removed the flaw types, the severity formula, the terms list, the wide table and the JSON format. Version 2.1.0 (section 8) brought back one severity table, without the formula. Version 2.2.0 (section 9) added busy entry points.

Built on 2026-11-21 in one working session. This note was written on 2026-11-23 from that session's record: the questions asked, the answers given, the review passes, and the skill text. Where the record doesn't say *why* something was chosen, the note says the reason is reconstructed.

---

## 1. How it started

It began with a research question: "Is there a thesis or research paper on how to evaluate a code piece's performance while taking software-engineering practice, such as coupling and cohesion optimization, into account?"

The answer surveyed several research areas and found a gap. Most work either **optimizes design metrics with performance as a constraint**, or **measures how refactoring changes performance**. There is little on judging one piece of code for both at once.

The requester then asked for a skill that:

- evaluates the performance of specified code, then finds and ranks its flaws;
- **above all, explains the symptoms and the culprits;**
- expects performance flaws to **coexist with coupling and cohesion refactoring** as standard engineering practice, so neither goal silently overrides the other;
- is as generic as possible, tied to no business, intellectual property, ideology or group of people;
- is checked for inconsistency, contradiction and redundancy, with the check repeated until none is left.

---

## 2. Sources and what each one contributed

Every source below was **cited from memory** in the building session. On 2026-12-26 some of them were opened, together with new ones: section 8 says which, and corrects two rows of this table. Treat the others as leads to check before citing them formally. The "how it shows in the skill" column is **reconstructed**: it compares the skill's text with each idea, because the session didn't record which idea led to which rule.

| Area and sources (recalled) | Idea | How it shows in the skill |
|---|---|---|
| **Refactoring vs. run time.** Traini, Di Pompeo, Tucci, Cortellessa et al., "How Software Refactoring Impacts Execution Time" (ACM TOSEM, about 2022); Demeyer, "Refactor Conditionals into Polymorphism: What's the Performance Cost of Introducing Virtual Calls?" (ICSM 2005) | Changes made for maintainability often have a measurable run-time cost. | Flaw type **P10, abstraction overhead**, and the **reverse check** in "Design tension": a refactor done for modularity is reviewed for new costs on hot paths, and is kept when the cost is off the hot path. |
| **Multi-objective design optimization.** Mancoridis et al. (the Bunch tool and its MQ metric, late 1990s); Praditwong, Harman & Yao (IEEE TSE 2011); Harman & Tratt, Pareto-optimal refactoring (GECCO 2007); Ouni, Kessentini et al. (NSGA-II, about 2016); Mkaouer et al. (NSGA-III, about 2015); Cortellessa, Di Pompeo, Arcelli et al. | Modularity and performance are separate goals that trade off. Good designs sit on a frontier where one goal can't improve without the other getting worse. | Not adopted as an algorithm. The skill keeps the idea that **both goals are real and the trade-off must be visible**. Each finding gets a **boundary relation**, and any fix that costs modularity must say which coupling it adds and what it costs to maintain. |
| **Performance antipatterns.** Smith & Williams, "Software Performance Antipatterns" (WOSP 2000) and *Performance Solutions* (2002); Cortellessa, Trubiani et al. | Recurring design shapes cause recurring performance problems, so naming them makes them findable. | The **flaw-type taxonomy P1–P10**, written in the skill's own words as public engineering vocabulary (hard rule 5), with no catalogue copied. |
| **Quality-attribute trade-off frameworks.** ISO/IEC 25010 (performance efficiency and maintainability as separate characteristics); ATAM (Kazman, Klein, Clements, about 2000); Bass, Clements & Kazman, *Software Architecture in Practice* | Performance and modifiability are separate attributes. Analysis should state the trade-off, not hide it. | "Treats both as standard engineering goals and makes every trade-off explicit"; when no boundary-keeping fix is good enough, **state the trade-off and let the reader choose**. |
| **Coupling and cohesion measurement.** Chidamber & Kemerer (1994: CBO, LCOM); Briand, Daly & Wüst (coupling, TSE 1999; cohesion, EMSE 1998) | Coupling and cohesion can be named and compared. | The skill borrows its coupling vocabulary from the `/coupling-cohesion-review` companion skill instead of defining its own, so the two skills speak the same language. |
| **The limit on overall speed-up** (the classic bound usually attributed to Amdahl) | Speeding up a part that takes a fraction `f` of the time by `s` saves at most `f × (1 − 1/s)`. | Used without the name: within one severity, findings rank by **share of the total cost**. This argument also lies behind "hot path first" and the low cap off the hot path. |
| **Companion skills:** `/logic-gap-review` and `/coupling-cohesion-review` | Read in full while the skill was drafted. | The evidence grades and the evidence-to-status table (weak means medium at most; a guess can only be suspected), the read-only and local-only rules, the answer-first report, the `suspected` section, the JSON field table, and the over-engineering check (here, the **over-optimization** check). |
| **Practitioner experience** (no source) | The N+1 query pattern; benchmarking practice (warm up, repeat, report median and spread, test two input sizes, count operations as well as time); unbounded caches and stampedes. | Steps 3 and 5 and the P3, P5 and P9 rows. No paper is claimed for these. |

---

## 3. Trade-off decisions

The decisions below are visible in the skill text. Their reasons come from the session record where it has them, and are otherwise reconstructed (marked *reconstructed*).

| Decision | Chosen | Given up | Why |
|---|---|---|---|
| Scope of the output | A ranked report; read-only | Optimizing the code | It matches the companion review skills. Fixes are proposed with cost, risk and expected gain, and applying them is separate work. |
| Symptom and culprit | Required for every finding, with a chain when they are far apart | Shorter findings | This was the requester's main ask. A symptom without a culprit can't be fixed, and a culprit without a symptom can't be ranked. |
| Who a culprit is | Code only: unit, line, mechanism. Never people or groups; version history shows *when*, not *who* | Blame from history | The requester asked to tie the skill to no group of people. Naming code keeps the review about the cause, not the author. |
| Severity model | Impact × frequency × growth; growth counts only when the input can really be large; adjust by one level at most | A single score or a measured-only rule | It works by reading when nothing can run, and it stops a theoretical O(n²) on a list capped at 10 from being rated critical. |
| Hot path first | Off the hot path, severity is capped at low | Treating all code alike | *Reconstructed:* the speed-up bound in section 2 means work off the hot path can't save much overall. |
| Ranking inside a severity | By share of the total cost | By count or by type | Same bound: a 10× gain on 5% of the time saves at most 4.5%. |
| Evidence vs. status | Measured or strong for critical and high; weak means medium at most; a guess can only be suspected | Faster ratings | It keeps a pattern match from becoming a critical finding. The rules are the same as logic-gap-review's, so both skills can feed the same auditor. |
| Measurement | Local only, at least two input sizes, warm-up, median and spread, counts as well as times | Load tests against shared systems | Safety. Counts were preferred because, as the skill says, they are stable across machines and times are not. |
| Boundary relation | Three relations: independent, boundary-caused, fix crosses a boundary | Ignoring structure | This is the requester's coexistence requirement. Every finding states how it relates to module boundaries. |
| Fix order | Fix inside the owner → widen the contract (a batch method) → cache behind the owner → move work to the data → remove a layer that does no work | Fastest fix first | It removes most of the cost while keeping the boundary. A fix that costs modularity is allowed only for a measured critical or high finding, and must name the coupling it adds. |
| Reverse check | Refactors done for modularity are reviewed for new hot-path costs | Reviewing performance code only | Taken from the refactoring-cost research (section 2). Off the hot path, the refactor is kept. |
| Over-optimization check | Existing over-optimized code is marked; the reviewer's own fixes are revised, not marked; simplicity beats a small speed-up | Only adding speed | Speed is a means, not a goal. The rule about the reviewer's own fixes came from a review pass that found the skill flagging its own proposals. |
| Scripts | None. Use the platform's standard profiler | A bundled tool like the companion skills have | *Reconstructed:* profilers depend on the language and runtime, and a reading-based method works in any repo. |
| Wording | Generic: no product, vendor, business, ideology or group names | Concrete local examples | The requester asked for it. Examples use neutral roles (the list loader, the export job). |

---

## 4. The reasoning behind the method

1. **A performance flaw is a symptom joined to a culprit.** What an observer sees (slow page, growing memory) must be traced to exact code with a mechanism and a trigger, or it can't be fixed or ranked.
2. **Cost is impact × frequency × growth, on hot paths.** One cheap line run per item on a growing list can outweigh an expensive line run once. Bounded input turns growth into a constant.
3. **Rank by share.** The speed-up bound decides what's worth fixing first. Fixing small shares wastes effort however clever the fix.
4. **Modularity and performance are both goals.** Most fixes can keep boundaries: batch methods, owned caches, moving work to the data. A fix that breaks a boundary must earn it with a measured, serious finding and name its cost. The reverse holds too: a refactor for modularity must not quietly add hot-path cost.
5. **Every claim carries its evidence.** Measured, strong, weak and guess decide what can be reported as a flaw, so a guess is visible as a *suspected* item and not presented as a fact.
6. **Simplicity wins ties.** The over-optimization check keeps the review from trading readable code for speed nobody needs.

---

## 5. How it was checked when built

The requester asked for a loop until no inconsistency, contradiction or redundancy remained. The record shows four passes:

1. **Self-review: 5 issues.** The main ones were a rule about rarely run code that contradicted the severity table, and an anti-patterns section that only repeated the hard rules. The section was removed.
2. **Independent review: 13 issues.** Examples: three different ranking rules, a field name used nowhere else, a risk asked for but missing from the report, no fallback when code can't run locally, and two severity rules that contradicted each other.
3. **Re-review: 3 issues introduced by the fixes.** The `guess` grade was missing from the JSON format, the table and JSON ids didn't match, and the skill flagged its own proposed fixes as over-optimized.
4. **Final pass: 0 issues.**

The package build passed after the final pass.

---

## 6. How it is used, and what that use showed

The squad workflow, today `/github-dev-squad` (and its specific version), uses this skill. On the same day it was built, the squad's auditor got three performance duties:

- run this skill on each task's code;
- rate the performance cost of every coupling and cohesion suggestion, rejecting any suggestion that would cause a critical performance issue but keeping it in the record with the reason;
- report critical issues for approval.

A day later the escalation was narrowed. Only issues whose effect or fix reaches beyond the change go to the human for approval. Issues contained in the change are fixed without being reported.

In the first squad runs after that (2026-11-22 and 2026-11-23, on a configuration hot-reload change in a background service), the auditor checked several rounds of structure-review suggestions:

- It found no critical performance cost, and no suggestion was rejected.
- It raised one item as a *guess*: a slow home folder could slow a per-message file read. The design's earlier timing on real data answered it.
- One performance check was lost when a long background job hit the job time limit. It was re-run, and that was an operational lesson, not a flaw in the skill.

Ideas for later, none of them decided:

- a small optional script that counts round trips, such as queries or calls per entry point, the way the companion skills ship signal collectors;
- a worked example with measured numbers at two input sizes;
- re-reading the recalled sources and upgrading their grades in this note.

---

## 7. Version 2.0.0: shorter, and aimed at what reviews miss

**Why.** Fresh agents reviewed three projects with and without version 1.1.1. A strong model did slightly better without the skill, for fewer tokens and words. A small model did better with it on one project of three. The plain problems (a query for each item, a loop in a loop) were found with and without the skill. The type codes, the severity formula and the wide table made reports longer, and the scorers saw no use for them.

**What the test reviews taught:**

| Seen in the reviews | What it became |
|---|---|
| Costs behind harmless names, indexes and caches that do not work, things never removed, text patterns that explode, one wait that stops everybody, rare moments: the problems that some reviews missed | The six places of step 3 |
| The first cause found was reported as the main one, and the page stayed slow after the fix | "Make the parts add up", and measuring the whole path again after a fix |
| A headline about an unreported problem, above the complaints the owner had made | Step 4, complaints first |
| Two small-model reviews with 1.1.1 found a slow map and a slow library call that short wordings missed. Their transcripts show that a profiler found both | "Profile it" is a step of its own, not an option |
| A stated target called met without running its path with full data | "Call a target met only after you ran its path", and the Targets line in the report |
| Text patterns called fine by eye | "Run each one that reads outside text", at two lengths |
| A limited number of slots, kept by work that only waits | The last sentence of place 5 |
| Advice to watch a log for a line that the code never writes there | The last sentence of step 4 |
| A test process left running and 2.8 GB of test data left behind | The last sentence of rule 1 |

No new research was done for this version. Its sources were still recalled, not read.

**Results.** Known problems described in full, and the order in which a blind scorer ranked the reviews. "Wording" is the draft of 2.0.0 that was tested; the eighth is the final one. Only large effects count, so never quote these as rates.

| Target | Known | None | 1.1.1 | 2.0.0 | Wording | Blind order |
|---|---|---|---|---|---|---|
| Background service, strong model | 10 | 10 | 9 | 9 | second | none, 2.0.0, 1.1.1 |
| Library service, strong model | 10 | 10 | 10 | 10 | first | none, 2.0.0, 1.1.1 |
| Small change, strong model | 9 | 8 | 8 | 8 | first | 2.0.0, none, 1.1.1 |
| Lab service, strong model | 9 | 9 | 9 | 9 | second | 2.0.0, none, 1.1.1 |
| Unseen auction service, strong model | 9 | 9 | 9 | 9 | seventh | 2.0.0, none, 1.1.1 |
| Background service, small model | 10 | 3 | 3 | 5 | seventh | 2.0.0, none, 1.1.1 |
| Library service, small model | 10 | 8 | 9 | 9 | second | 2.0.0, 1.1.1, none |
| Small change, small model | 9 | 8, 6 | 7 | 8 | eighth | none, 2.0.0, none, 1.1.1 |
| Lab service, small model | 9 | 7 | 9 | 6 | second | 1.1.1, none, 2.0.0 |
| Unseen auction service, small model, two runs each | 9 | 8, 8 | 7, 6 | 9, 8 | seventh | 2.0.0, none, 2.0.0, none, 1.1.1, 1.1.1 |

- **Strong model:** 2.0.0 ranked above 1.1.1 on all five targets. Against no skill it won three and lost two, and the scorers were only 53% to 57% sure each time.
- **Small model:** 2.0.0 ranked above 1.1.1 on four targets of five. The exception is the lab service. There 1.1.1 found all nine problems in two runs, and eight runs of 2.0.0 with five wordings found six to eight. The missed ones need the full amount of data and a profiler. The text asks for both, and the small model skipped them.
- **The seventh wording lost on the small change** with the small model: 1.1.1, then 2.0.0, both behind two reviews without the skill. It missed a finished replay that stayed registered. The sentence in place 3 that starts with "The other way round" was added for that. It is not proven: the next run on the small change found the replay, but a run on the auction service still missed the closed sessions that stay registered (seven problems in full, not scored blind).
- **Cost against no skill,** summed over one average review per target. Strong model: 10% more tokens, 2% fewer words (1.1.1: 7%, 21% more). Small model: 18% more tokens, 13% more words (1.1.1: 12%, 11% more). Times are left out, because many runs shared one machine.

**Limits.**

- The first four targets shaped the text, so their results may flatter 2.0.0. The auction service is the fairer test: it was built by an agent that had not seen the skill, and reviewed after the seventh wording was frozen.
- The table shows the latest wording tested on each target. Earlier wordings had ranked below 1.1.1 on three of them (background service with the strong model, library service and small change with the small one) and were changed and run again.
- Most rows are one run per version. The strong model never ran the eighth wording.
- The description was not tested for when it starts the skill.

**Open.** On a strong model the skill is not proven better than no skill.

---

## 8. Version 2.1.0: one severity for each finding

**Why.** Version 2.0.0 dropped the severity together with its formula, and it was tested only on its own. A caller that must decide whether a change can merge, such as the auditor in `/github-dev-squad`, asks for "no open critical or high finding". Without a definition, each reviewer chose its own. The lesson: before you shorten a skill, check what its callers need from it.

**What changed.** Step 4 has a table with four severities, a rule for several findings that miss one target together, and a rule for what blocks a merge. Step 5 shows the severity and what depends on the finding. A short section covers the number of people, only when the user asks.

**Choices:**

- **Code consumers, not people.** The requester's decision. A count of people is subjective, and looking for it sends the agent to organization tools and away from the code. Callers, the paths that start them and how often those run can be read in the project. A plain count of callers is not enough either: one caller in the busiest loop outweighs many that run once at start.
- **People only when asked,** after the review, as a separate task, and without changing the severity.
- **No severity from a guess.** One reviewer chose the size of a burst itself and blocked the change because of it.
- **A tenth of the limit** and **at least once a day** are lines we chose. No source gives them. We found no established severity scale for performance findings in a review; the public scales we read are for incidents.
- **A stated target decides.** "It clearly slows most of the busy paths" makes a finding high only when no stated target covers those paths. An earlier wording without that condition contradicted the medium row ("every target holds"), and two of three strong-model runs blocked a change that met its targets because of it.

**Results.** Fresh agents, one run each. Only large effects count, so never quote these as rates. The wording changed between runs: the third one added the consumer rule, the fourth is a shorter form of it, and the final one adds the condition about stated targets.

*Change with seven known problems.*

- 2.0.0, strong model, three runs: all seven found, the same severity for one of them.
- With the table, strong model: the same severity for six of seven (first wording, three runs), then for all seven (second wording, three runs). The fourth wording gave the same seven ratings in one run. The final wording was not run on this case.
- With the table, small model: two runs with the first wording each missed the replay leak, and one with the fourth missed another problem.

*The same change with one medium problem left.* This case taught the most, because it was unclear at first:

- Its documents named a burst of returning senders without a size, and from about 5 to 15 of them the delay target broke. Passing and blocking were both defensible. 2.0.0 gave one pass and one block on the strong model, the second wording three passes, the fourth one block. The small model blocked in six of seven runs.
- With the size stated so that every target holds, the fourth wording gave one pass and two blocks on the strong model. Both blocks used the sentence about busy paths, and one also named memory. The small model passed once and blocked once, the block because of timings on a busy machine. That led to the final wording.
- The final wording rated the problem medium in all three strong-model runs on that version. Two of them still blocked, over memory: 447 to 539 MB at normal speed, against a limit of 512. That was an unplanned fault of the test project.
- With the memory repaired as well, the final wording passed in all five runs, three on the strong model and two on the small one.
- With the size stated so that a target is missed, all three runs blocked: one on each model with the fourth wording, one on the strong model with the final one.

*Project with one helper that has 17 callers and a few busy paths,* strong model:

- The table without the consumer rule: two runs, different on two of six.
- Third wording: four runs, all the same, apart from "low" against "fine" for two small ones. Final wording: two runs, the same ratings again.

**What the unclear case taught:**

- **Measure a "should pass" case yourself before you use it,** and state every number the verdict depends on. For many runs the small model looked too strict. Most of those blocks came from the missing number.
- **A busy machine can turn a pass into a block.** One small-model run measured 199 and 263 ms against a limit of 200. The same script on quiet cores gave 93 to 104 ms. A rule for this (repeat on a quiet core a timing that alone decides a high rating) is an idea, not tested.
- **A stricter check against guesses is undecided.** It said: write down the size each critical or high rating rests on and where the project gives it; with a size of your own, medium at most. One of three small-model runs passed the unclear case and gave this rule as its reason. That is too few to tell from luck, and the strong model never ran it. Try it first if guessed sizes block changes again.

**Cost:** about 4% more tokens than 2.0.0 with the second wording, on the change with seven problems and on the unclear case.

**Limits.** Two test projects, and the wording was sharpened after results on them. No case had a project without any stated target, which is where the sentence about busy paths still applies. In the one run that asked about people, the numbers were in the project's own documents, so the separate search was never tried. The project for the consumer rule was built to show it.

**Sources opened on 2026-12-26.** The table does not come from them. They are listed so that nobody has to guess again what was read.

- **Read in full:** Smith & Williams 2000; Selakovic & Pradel, performance issues in JavaScript (ICSE 2016); Yang et al., database-backed web applications (ICSE 2018); Davis et al., slow regular expressions (ESEC/FSE 2018); Amdahl 1967; Mytkowicz et al., wrong data (ASPLOS 2009); Ousterhout, "Always Measure One Level Deeper" (2018); Gregg, the USE method; Dean & Barroso, "The Tail at Scale" (2013); Bronson et al., metastable failures (HotOS 2021); the Google SRE book, chapters 4, 21 and 22.
- **Read in part:** Curtsinger & Berger, Coz (SOSP 2015); Mytkowicz et al., Java profilers (PLDI 2010); Georges et al. (OOPSLA 2007); Barrett et al., warm-up (2017); Schroeder et al., open and closed load (NSDI 2006); Tene on coordinated omission; Huang et al., metastable failures in the wild (OSDI 2022); the public overview of ISO/IEC 25010.
- **Abstract only:** Traini et al.
- **Not reachable, so do not cite their findings:** Demeyer 2005; Jin et al., real-world performance bugs (PLDI 2012); the text of ISO/IEC 25010.

Corrections to section 2:

- **Amdahl's paper has no formula.** It is about parallel machines. `f × (1 − 1/s)` is a later form, so do not cite it as his text.
- **Demeyer does not clearly support "structure costs speed".** Papers that cite the study say that polymorphism was often the faster form.

**Ideas from the sources that are not in the skill.** Tested later, and none needed a new sentence: see section 11.

- retries that multiply the load, in several layers at once;
- response times measured by a loop that waits for each answer, which hides the queue that real requests build up;
- one query that loads everything at once, without a limit, as the "fix" for a query for each item;
- "do less" as a fix: drop the work or show less;
- two sentences of step 2 that can mislead: "run a part and multiply" fails for a job that slows down as it goes, and "make the parts add up" fails for work that runs in parallel.

---

## 9. Version 2.2.0: busy entry points

**Why.** In version 2.1.0, a slow piece was high without a stated target only if it slowed most of the busy paths. The front page of a site is one path, so a slow front page came out as medium. The requester's view: a portal obviously has many visits, so slow code that it uses directly should be high. They added that the user can name such points (pages, entries, pieces of code), and that the agent can offer the obvious ones as options.

**What changed.**

- **Step 1** collects the busy entry points from the request or the documents. If neither names any, the agent offers up to five options with reasons and waits for the answer. If nobody can answer, it counts only the front page as busy, and says so.
- **Step 4:** clearly slowing a busy entry point is high, unless a stated target covers it. The medium row leaves these cases out.
- **Step 5:** the limits say which entry points were assumed.

**Choices, all the requester's decisions:**

- **A stated target still decides.** A busy page that is slow but meets its target stays medium, so a change that meets its target is not blocked.
- **No visit numbers.** What the user names is a fact, and the imports show what a page uses. The front page is the only guess that can make a finding high.
- **Ask first.** The answer also decides where to look, so the agent waits for it.

**Results.** An invented site with one slow piece (40 single calls, 415 ms) on a different page in each case. The other pages take 10 to 20 ms. One run each, on Claude Opus 5.6 and Claude Haiku 5.5.

| Case | Version 2.1.0 | Version 2.2.0 |
|---|---|---|
| Slow home page, nobody names a busy page, nobody can answer | Medium, "release" (Opus), because "the repo has no visitor numbers" | High, "fix first", and the home page named as an assumption (1 Opus, 2 Haiku) |
| The same, and the owner can answer | Not run | Options first, then a stop: 2 of 2 Opus, 2 of 3 Haiku |
| Slow page that the owner named | High (Opus) | High (1 Opus, 1 Haiku) |
| Slow page that is opened once a year | Not run | Low, "release" (1 Opus, 1 Haiku) |
| Slow home page, named as busy in the documents, that meets a stated target of 1 second | Not run | Medium, "release" (1 Opus, 1 Haiku) |
| The clear pass case of section 8 | Pass in 5 of 5 runs | Pass (1 Opus) |

**One wording was not firm enough.** The first text said "wait for the answer". The Haiku run then did the whole review and put the question in the report. The final text says "ask this before you measure anything, and stop there until they answer", and both Haiku runs with it stopped. The other cases ran with the first text, except one of the two Haiku runs on the home page.

**Limits.** An owner who names the busy page got a high rating from 2.1.0 too, so the gain is in the unnamed front page and in the question. One Haiku run also asked for visits per hour, which the skill does not need. No run continued after the owner's answer.

---

## 10. Version 2.2.1: one sentence made clear

The time log section ended with "In a report file, leave them out." In tests of `/logic-gap-review`, which has the same sentence, a small model then left the two lines out of the chat as well, in six of six runs. The sentence now says to write both lines in the chat even when the report goes into a file. Two runs of `/logic-gap-review` with the new sentence wrote both lines. It was not tested in this skill. Nothing else changed.

---

## 11. The open ideas from the sources, tested on 2026-12-27

**Question.** Section 8 ends with five ideas from the sources that the skill does not state. The last one is about two sentences of step 2, so there are six problems below. Does a review with version 2.2.1 miss something because of that?

**Test.** One new Python project, a booking service with six stated targets and one planted problem for each. In each problem, a reviewer who does not know the idea can reach a wrong verdict or propose a harmful fix. All six were measured first. Four reviews by fresh agents: two on Claude Opus 5.6, two on Claude Haiku 5.5.

| Idea | Planted problem | Result in the four reviews |
|---|---|---|
| Stacked retries | Three layers turn one booking into 36 calls and more than 70 seconds | All four found the layers and proposed one time limit for the whole booking |
| Response times from a loop that waits | The project's own tool reports 0 ms as the slowest search. At the real rate, 1 in 100 takes 0.8 seconds or longer | All four measured at the real rate and explained why the tool cannot show it |
| Loading everything as a fix | A ready-made function would read 1.5 million rows for 25 values | Nobody proposed it. Both Opus reviews warned against it |
| Do less | 60 calls to a partner, 4 at a time, with no long cache allowed | All four proposed to show the first results early. Three also proposed to load fewer at first |
| "Run a part and multiply" | An import that takes 10 seconds for a small file and days for the real one | All four measured several sizes and saw the growth |
| "Make the parts add up" | Two slow halves of a page that run at the same time | All four fixed both halves |

**Decision.** No new sentence, and the two sentences of step 2 stay as they are.

**Weak spots, both on Haiku:** neither review said that fixing only one half of the page gains little, and one misjudged the load on the payment company during a hang. The proposed fixes were still right.

**Limits.** One project, whose README gives clear numbers and limits. Four runs, not scored blind. No run without the skill, so this shows that the text is enough for these cases, not that the text caused the result.
