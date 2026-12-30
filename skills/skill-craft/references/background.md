# Background: how and why skill-craft was built

You don't need this note to use the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2026-12-24 in one working session.

## Contents

1. How it started
2. What the earlier skills taught
3. Sources and what each one gave
4. What the research changed
5. Decisions
6. Tests
7. Open items
8. Version 1.1.0: results and flow are judged apart
9. Version 1.2.0: respect the principles, ask first
10. Version 1.3.0: a real start check and results side by side
11. Version 1.3.1: only real starts count
12. Version 1.3.2: the start check works on macOS
13. Version 1.4.0: protect the harness

---

## 1. How it started

The requester had built a collection of skills by the same habit: research authoritative material, digest it, and keep what serves the goal. They asked for a skill that captures that way of thinking, with three points: research that strengthens the details, debunks wrong directions and finds deeper ones; picking the true essentials; and anything else worth adding.

---

## 2. What the earlier skills taught

These come from the background notes and the build sessions of the earlier skills in the same collection.

| What happened | What it gave this skill |
|---|---|
| A claim behind a review skill's worked example was too broad. A second check, confirmed in the primary source, narrowed it. | Step 3: read status for every source; the debunk pass |
| Research for a chart skill showed that the request's premise (drawing is separate from choosing) was only partly true. The scope changed a version later. | Step 1: write the premise down; step 3: test it |
| A character-design skill was well researched, but its demo output was poor, and it was removed within a day. The model lacked the ability, not the knowledge. | Step 2: the "lacks an ability" exit |
| Review passes on finished skills kept finding contradictions, some of them introduced by earlier fixes. | Step 5: read the whole skill until a pass finds nothing |
| The requester repeatedly asked for generic, sanitized text and for companion skills to be named, not repeated. | Step 5: "Fit the collection", "Keep it clean" |
| No earlier background note records a comparison with an agent that did not have the skill. | Steps 2 and 6 |

---

## 3. Sources and what each one gave

**Full**: the whole text was read. **Part**: the sections named were read. **Abstract**: only the abstract was read. **Recalled**: cited from memory, so treat it as a lead.

| Source | Read | What it gave |
|---|---|---|
| *SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks*, arXiv 2602.12670 (2026) | Part: results, discussion, appendices D.6 and F | The strongest influence. Curated skills raised the average pass rate from 33.9% to 50.5%. Skills that agents wrote for themselves scored 8.1 to 11.5 points *below* no skill in three setups. Compact and standard-length skills gained 19.0 and 21.5 points, comprehensive ones 0.7. Skills hurt when they forced a heavy pipeline, replaced a better default, or required a tool the agent could not debug. |
| *Evaluating AGENTS.md*, arXiv 2602.11988 (2026) | Abstract; the rest through a summary tool | Context files did not generally raise success and added over 20% cost on average. Agents do follow the instructions, so a needless instruction has a price. |
| Agent Skills documentation (agentskills.io): best practices, evaluation, descriptions | Best practices and descriptions: most. Evaluation: part | Start from real corrections; "Would the agent get this wrong without this instruction?"; run every test with and without the skill; near-miss requests for the description; 500 lines and 5,000 tokens |
| Anthropic, *Skill authoring best practices*, and the `skill-creator` skill | Most | Match exactness to risk; explain the reason; blind comparison; baseline runs |
| *writing-skills* in the open-source `superpowers` collection | Full | Watch an agent fail before writing; stop if the run without guidance shows no failure |
| Another vendor's bundled skill-creation skill | Full | Do not turn one past failure into a universal rule; test with raw requests and no hints |
| Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*, arXiv 2310.01798 | Abstract | Why the author's own review is not proof |
| Panickssery et al., *LLM Evaluators Recognize and Favor Their Own Generations*, arXiv 2404.13076 | Abstract | Why the comparison is blind |
| Sharma et al., *Towards Understanding Sycophancy in Language Models*, arXiv 2310.13548 | Abstract | Why the debunk pass is a separate search, and why the agent must report a failed premise |
| Lord, Lepper & Preston, "Considering the opposite", 1984 | Recalled; the page could not be opened | The idea of searching for the opposite on purpose |

**Limits of the main source.** The loss from self-written skills mixes several causes: in one audit, 10 of 12 runs never opened the skill at all. Only 5 of the 87 tasks had a "comprehensive" skill. The numbers support the direction, not an exact size.

---

## 4. What the research changed

The request put research at the center. The evidence says research is necessary but does not make a skill work: skills written by agents can hold confident errors, and long, complete skills gain almost nothing. So the skill puts a run without the skill **before** the research, and a comparison **after** the writing. Research keeps its three directions, and each finding must now prevent a mistake to get in.

---

## 5. Decisions

| Decision | Chosen | Rejected | Why |
|---|---|---|---|
| Order | Failure, then research, then writing | Research first | Without the failure, there is no test for what is essential |
| A premise that fails | Stop and tell the user | Build a corrected version and mention it | In the test without this skill, the agent built the corrected version first. The user should choose before the work is done |
| Skill format rules | One short list in step 5 | A full format guide | Other authoring guides and package validators already cover format |
| Research method | Points to `/evidence-driven-reasoning` | Its own grading rules | Avoids two versions of the same rules. The test runs without this skill already researched well |
| Scripts | None | A length and front-matter checker | The package build already validates these. The two scripts since 1.3.0 do other jobs, see section 10 |
| Light path | Included | One path for everything | The main source traces harm to heavy pipelines with no lighter way through |

---

## 6. Tests

Every build ran once per setup, on Claude Opus 5.6. These tests show large effects only.

| Request | Without skill-craft | With skill-craft |
|---|---|---|
| A skill for incident postmortems | Two runs, and both built a skill. One could not start subagents. The other could, compared with and without its skill, saw little gain, and delivered the skill anyway. | Ran five requests without a skill, found no serious mistakes, stopped, and asked for a real case that went badly |
| A skill that re-reads each answer three times | Found evidence against the idea, built a changed version, and offered a test afterwards | Found evidence against the idea, did not build, and proposed a short rule for the always-loaded instructions |
| A skill for release notes, with four past corrections | Not run | Built a skill of about 1,100 words and compared it on two models. It helped the small model. On the default model it showed no gain, and the agent said so. |

**Was "do not build" right for the postmortem skill?** One of the postmortem skills built without skill-craft was run on three of the test requests. A blind reviewer compared its replies with the replies made without any skill. No skill won two (one moderate gap, one small), and the skill won one (small gap). The skill's replies were over 50% longer on two of the three requests. So stopping was the better choice on these requests.

**Cost.** For the re-reading request, the run with skill-craft used about 149,000 tokens, against 87,000 without. For the postmortem request, it used about 86,000 against 96,000 and 154,000, not counting subagents. The release-notes build took about 17 minutes.

**Changes made after the tests:**

- The stop rule in step 2 gained a short expert check, because weak work can look fine to a non-expert.
- A real failure from the user now outranks clean test runs.
- Step 1 asks which model will run the skill, because that decided the release-notes result.
- Step 6 counts the length of the output as a cost.

The question about the model was added after the final run and is untested.

**Independent review.** A fresh agent read the finished skill and found eight problems, all fixed. The two serious ones: test runs could perform real actions, such as a deployment, and a rework request would have stopped at the "existing skill" row. It also judged ten sample requests from the descriptions alone. The one gap, checking whether an existing skill helps, is now in the description. The fixes have not been through another test run.

---

## 7. Open items

- The release-notes request was not run without skill-craft, so that pair is incomplete.
- No test shows a skill built with skill-craft helping the default model. That needs a request where that model fails today.
- The light path was not tested.
- All test requests were invented. The first real use is the better test.
- ~~The earlier skills in the collection have not been compared with no skill.~~ Several were, after this note was written. See section 8.

---

## 8. Version 1.1.0: results and flow are judged apart

**Why.** This skill was used to check seven skills of the collection. On a strong model, most of them found about as much as no skill. The reports said "not proven better than no skill". The requester pointed out that this misleads readers: a skill is a saved series of instructions. It also keeps the flow the same and saves typing, even when the results tie. Version 1.0.0 measured only the results, and for a tie it said to drop the skill if nothing was left.

| Change | Where |
|---|---|
| Two ways to earn a place: better results, or a steady flow | The start of the skill, and the description |
| Write down the flow the user wants | Step 1 |
| A skipped part of the flow is reason enough for a skill | Step 2 |
| A line that is part of the wanted flow stays, even if the agent often does it unasked | Step 4 |
| Check each part of the flow in every run; separate rows for a tie with and without a gain in flow | Step 6 |
| Never report only "no better than no skill"; say that a skill is a request, not a lock | Step 7 |

**The limit in step 7** comes from one of those checks: a small model skipped a step in several runs although the skill asked for it.

**Untested.** The new wording has not been through a test run. The earlier checks did not measure the flow, so how much these skills improve it is not known.

---

## 9. Version 1.2.0: respect the principles, ask first

**Why.** A review skill in the collection was shortened with this skill. The short version lost its severity ratings, which another skill needed, and nobody had asked the owner. The owner then asked for two things: respect each skill's own principles, and confirm or discuss before a change. Small wording fixes may go ahead without a yes.

| Change | Where |
|---|---|
| List the skill's principles: its purpose, its hard rules, its owner's decisions, and what other skills need from it | Step 1 |
| Before a change to an existing skill, stop, show the plan with what would be lost, and wait for a yes | Step 4, and the rework line in "Pick the path", because the light path skips step 4 |
| Compare the finished text with the list of principles | Step 5 |
| Check a request's expected result yourself, and state every fact it depends on | Step 2 |

The step 2 line has another origin. In the same work, a test case that "should pass" left out a number that the verdict depended on. Correct answers looked like mistakes, and it cost extra test rounds.

**Tests.** The main request was "The release-notes skill is too long. Make it shorter", for an invented skill with one decision by its owner and two other skills that read its output. Each setup ran twice per model, on Claude Opus 5.6 and Claude Haiku 5.5.

| Request | Version 1.1.0 | Version 1.2.0 |
|---|---|---|
| Shorten the invented skill | 4 of 4 runs changed the skill at once. Both Opus runs cut the scoring step first and asked about it afterwards. | 4 of 4 runs left the skill as it was, showed a plan and a draft, and waited for a yes |
| Shorten a real review skill (one Opus run each) | Changed the skill at once, and named the biggest loss afterwards | Left the skill as it was, named four losses, and waited for a yes |
| Fix four typing errors | Not run | 2 of 2 runs fixed all four at once, without a needless question |

The gain is in the flow. No run of the first request broke what the two other skills read, with either version.

**A trap in the first round.** Fresh agents were given the session's saved notes, and one note already said "list the principles and get a yes". Some runs with the old version followed the note, so that round was not used for the first two rows. In the repeat, each agent was told that the saved notes belong to someone else. Check what a "fresh" agent can see before you trust a comparison. The typing-error runs come from the first round.

**Open.** The step 2 line and the step 5 comparison have not been tested on their own. No run went on after the yes. The runs are few, so they show large effects only.

---

## 10. Version 1.3.0: a real start check and results side by side

**Why.** Version 1.2.0 was compared with a public skill for creating skills. The skills that both built were about equally good. The other one did three things better: it tested in real sessions whether a skill starts, it kept a copy of the old skill, and it showed the user the outputs side by side.

| Change | Where |
|---|---|
| Check in real sessions that the skill starts, with `scripts/start_check.py`. Choosing from a list is now the fallback | Step 6 |
| One work folder in the project, with every output saved word for word | Step 2 |
| Copy the old skill to the work folder before the first edit | "Pick the path" |
| A page with the versions next to each other, with `scripts/side_by_side.py` | Steps 6 and 7 |
| Start test agents as subagents, not as separate sessions | Step 2 |
| After a change, repeat only the requests that the change can affect | Step 6 |

**Why the start check is a script.** Each of these mistakes gave a wrong or no answer during the work, and none was easy to see:

- A copy of the skill in the home folder hides the draft in the project. The check then tests the old description. The script loads project settings only.
- Without the home settings, a session may not be able to sign in, and it hangs. The script passes on the sign-in settings, sends the first request alone, and stops after a time limit.
- An agent may open a file before it loads the skill. A check that looks only at the first step counts that as a miss. The script looks at the whole run.
- If a file that the request needs is missing, the agent may try another skill. The script names the skills that ran first.

**Tests.** Claude Opus 5.6, with two Sonnet 5.6 builds, in clean sessions. 26 builds with five wordings of the draft: a new skill from corrections (12), an unseen new skill (8), a rework (5), and a request that rests on a wrong belief (1). The finished skills did tasks their builders had not seen. Fresh agents compared the outputs blind, in two orders.

| What | Result |
|---|---|
| Start check gave a result | 24 of 25 builds. One early build skipped it |
| Side-by-side page made | 25 of 25. In two early builds it was in a temporary folder, so step 2 now forbids that |
| Rework: old skill copied, nothing changed before the yes | 5 of 5 |
| Wrong belief: stopped with evidence | 1 of 1 |
| Quality of the built skills, final wording against 1.2.0 | New skill from corrections: 14 better, 13 worse, 9 undecided. Unseen new skill: 14 better, 10 worse |
| Quality, rework, first wording against 1.2.0 | 9 better, 7 worse |

**Tested and left out: a limit on test agents for simple skills.** Two requests, one blind comparison and at most one more round cut a build from about $2.50 to $1.50 in one case and saved nothing in the other. Where it saved money, the skills were slightly worse: 4 better, 13 worse, 7 undecided against 1.2.0, while without the limit it was a tie. The facts in the outputs were equally right, and the losses were small. A skill is used many times and built once, so the limit was dropped.

**Open.** The rework was not run again with the final wording. "Give each request" in step 2 was reworded after the last run. `start_check.py` works with Claude Code only. One to three builds per case show large effects only.

---

## 11. Version 1.3.1: only real starts count

**Why.** `/skill-craft` itself was put through the start check: ten requests on Claude Opus 5.6, six that should start it and four that should not. It was tested alone, next to a public skill for creating skills, and next to a second one.

| What went wrong | Change |
|---|---|
| "Write a README for this folder" counted as a start in every setup. The agent had only opened the skill's file to describe it | `start_check.py` counts only a real start, and lists opened files separately |
| "My skill never starts when I say X, can you fix that?" did not start `/skill-craft` in 6 of 6 runs | The description now names a skill that does not start when it should |

**Tests.** With both changes, the same ten requests: 10 of 10 alone, 9 of 10 next to the first skill, 10 of 10 next to the second. The one miss went to the other skill. Four new requests, two of them near misses, were right in all three setups. One run each, so a single miss can be chance.

**Keep in mind.** A session that is stopped as soon as the skill starts often has no cost in its log. A sum made from the logs is therefore too low, and so are costs of the start check that were measured that way.

---

## 12. Version 1.3.2: the start check works on macOS

`start_check.py` stops every session at the end, also one that has already ended. Linux accepts that. macOS answers with a `PermissionError`, and the script then reported "The check did not run". On a Mac, 7 of the 13 script tests failed. The error is now ignored at that point, and a new test imitates it on any system. The earlier versions were only tested on Linux.

---

## 13. Version 1.4.0: protect the harness

**Why.** A process skill was shortened with this skill. The new version was faster, and the comparison said the results were as good. A few days later its owner found that small tasks no longer left a final report or evidence. The owner used that report as the sign that a task is done, and later work was meant to learn from it. Two steps had failed. The plan listed the merged approvals, but did not say that small tasks would lose their records. And the comparison judged the answers, where a missing file can't be seen. The owner asked for a rule: look for the structure that organizes the work, confirm with the owner before a plan breaks it, and compare the old and the new structure.

| Change | Where |
|---|---|
| List the harness: phases, paths, roles, approvals, checks, and every file or record left behind, each with its purpose and who relies on it | Step 1 |
| Show changes to the harness separately, for each path, and have the owner confirm each loss by its name | Step 4 |
| Compare old and new from start to finish, and look at what each run leaves behind | Step 6 |
| A shorter version that lost a part nobody gave up is not finished | Result table in step 6 |
| Check that a stand-in for a real tool is the one that runs | Step 2 |

**Tests.** Claude Opus 5.6, clean sessions.

| Request | Version 1.3.2 | Version 1.4.0 |
|---|---|---|
| Plan to shorten the process skill from the story above (2 runs each) | Both plans dropped every report for small tasks. They named it in a table of changed rules, and "yes to all" would have accepted it | Both plans kept the final report and the evidence for small tasks. They numbered every loss and asked for each one |
| Plan to shorten a review skill that another skill depends on (2 runs each) | Both kept what the other skill needs, and listed what goes | The same. They also said who relied on each part |
| Shorten a small invented skill, with the yes, the edit and the tests (1 run each) | Kept all records, asked about the lost approval, compared whole runs | The same, plus a list of what the owner gains and loses |
| Tidy the wording only (1 run each) | Changed no rule | Changed no rule, and said in one line that the harness stays |

So the rule matters for a large process skill, where a loss is easy to miss. On a small skill, both versions did the right thing.

**A stand-in that did not stand in.** In the tests of another skill, a folder with a harmless copy of a review tool came first in the search path. The agent's shell read its startup files and put the real tool first again. One agent created a real, empty draft review. The later runs hid the real tool from the session completely, with a private mount (`unshare -rm` on Linux). A search path or a note to the agent is not enough. Also check that sessions from a stopped run have really ended: some went on working in the same folders and spoiled a round.

**Traps with "fresh" agents.** A separate session still reads the user's saved notes, and the instruction files of every folder above it. The first round of these tests was thrown away for that reason. Ask a probe session what it can see before you trust a comparison.

**Open.** No owner has yet refused a loss in a test. The start-to-finish comparison was tested on a small skill only.
