# Background: how and why critical-research was built

You don't need this note to use the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2027-01-01 in one session.

## 1. How it started

The owner asked for a research skill that combines `/evidence-driven-reasoning` and `/devils-advocate`: whenever a request aims at a conclusion based on research, the conclusion goes through a critique. Some critiques are accepted and change the conclusion. The others are rejected, and the reason is shown. Then the skill asks whether to go through the critique again, and repeats the same process after a yes.

A change must keep:

- It starts by itself on a research question. The owner does not have to ask for the critique.
- Accepted critiques change the conclusion, and the report says what changed.
- Every rejected critique is shown with its reason.
- The question about another round, and no new round without a yes.

It is a skill of its own because neither source skill judges critiques or repeats, and `/devils-advocate` leaves the agent's own answers out on purpose.

## 2. What agents do without the skill

Fresh agents, Claude Opus 5.6. They loaded `/evidence-driven-reasoning` by themselves in all four runs, and the answers were good. None showed a critique of its own conclusion, and none offered another round. Typical faults that were left: an important study not found, "most" where the data said half, and an exception that was wider than needed.

## 3. Sources and what each one gave

All were read in part, in the text of the paper itself.

| Source | What it gave |
|---|---|
| Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*, arXiv 2310.01798 | Against the idea: without outside feedback, models got worse when they reviewed their own answers (GPT-4 on math problems: 95.5%, then 91.5% after one round and 89.0% after two) |
| Kamoi et al., *When Can LLMs Actually Correct Their Own Mistakes?*, arXiv 2406.01297 | The condition: it works where reliable outside feedback exists. The bottleneck is the quality of the feedback |
| Gou et al., *CRITIC*, arXiv 2305.11738 | Critique with tools helps, critique without them adds little or harms. Two to three rounds give most of the gain |
| Laban et al., *Are You Sure?*, arXiv 2311.08596 | Challenged models flipped their answers 46% of the time and lost 17% accuracy on average. So "fair point" is not a reason to accept |
| Madaan et al., *Self-Refine*, arXiv 2303.17651 | Failed refinements came mostly from wrong feedback, not from bad editing. Later rounds gain less |
| Dhuliawala et al., *Chain-of-Verification*, arXiv 2309.11495 | Checks that can't see the first draft repeat fewer of its mistakes. So the critic gets the conclusion and the sources, not the reasoning |
| Panickssery et al., *LLM Evaluators Recognize and Favor Their Own Generations*, arXiv 2404.13076 | Models prefer their own text. So "I still think so" is not a reason to reject |

The papers test older models and mostly short tasks with one right answer. They support the direction of the rules, not a size of the effect.

Rejected: a fixed number of rounds (the owner decides), several critics at once (Huang et al. found debate no better than asking several times and voting), scores for each critique, and a changed description for the two source skills (the start check showed no conflict).

## 4. Tests

Runner and judges: Claude Opus 5.6. One run per version and question, so these results show large effects only. The judges saw only the conclusion part, without the critique sections, did not know which one had the skill, and checked sources or data.

| Question | Blind judge prefers | What the critique had changed |
|---|---|---|
| Four-day work week for a software company | Skill, 70% sure | It found a controlled French study that the first conclusion had missed |
| Did text reminders work? (data with a known answer) | Skill, 62% | "Most of the drop is a counting change" became "half". The answer without the skill kept "most" |
| UUIDv7 or bigint, first wording | No skill, 60% | A penalty measured too high was corrected, but the answer ended in "it depends" |
| The same, final wording | Skill, 62% | See below |
| Build or buy a login (final wording only) | Skill, 66% | The recommended plan had no check for leaked passwords |

- **The one change after the first wording:** the conclusion must work on its own, and must say what to do when the user can't find out a fact it depends on. It was written because of the UUID question, so that question can't prove it. That repeat run also started from the saved critique, not from the beginning. The login question had not been seen before.
- **Flow:** in all four full runs there was a separate critic that loaded `/devils-advocate`, accepted and rejected points with reasons, and a question about another round at the end. No run started a second round by itself.
- **Second round** (library question, with a doubt added by the user): a new critic, the doubt answered first, one mistake of round 1 corrected, and the advice to stop.
- **Start check** in real sessions: 8 of 8 as wanted (four research questions, four near misses), next to four similar skills, among them `/evidence-driven-reasoning` and `/devils-advocate`.
- **Cost of one round:** 2.5 to 3.2 times the written tokens of an answer without the skill (three questions counted, critic included), and two to four times the time (three questions, 8 to 15 minutes instead of 3 to 7). The report is 1,200 to 1,600 words instead of 800 to 1,100 words. The conclusion part alone is about as long as a normal answer.
- **Version 1.1.0** (the owner asked for `/crystal-clear` for the wording of the report): one run on a new question, whether a team of six needs two reviewers. All parts of the report were there, and all 13 points of the critic were accounted for. About 1,060 words. Not compared blind with 1.0.0.

## 5. Open items

- Not tested: smaller models, agents other than Claude Code, a session that can't start subagents, a scheduled job with nobody to answer, and a third round.
- The library and four-day-week questions ran with the first wording and were not repeated.
- Nobody compared round 2 with round 1 blind.
- The judge of the login question missed two things in the skill's answer: a limit in a price table, and the advice to ask customers first.
