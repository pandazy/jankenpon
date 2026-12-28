# Background: how and why evidence-driven-reasoning was built

You don't need this note to run the skill. Read it before you change the skill, so that a change does not undo a decision that was made on purpose.

## 1. Where it came from

The skill answers a failure that its owner kept correcting: an agent states a conclusion as a fact, and the proof is thin, missing or out of date. The owner's own questions show it: "How did you test it?", "Are you sure?", "Did you verify it end to end?", "Can you give me a link that proves your points?".

Versions up to 2.1.1 had three layers: A (state the evidence), B (a loop that strengthens weak points) and C (research with an explicit Bayesian update and charts). No background note was written for them.

Version 3.0.0 (2026-12-26) is a rewrite. It has about 1,000 words instead of 2,500.

## 2. What the check of 2.1.1 showed

Fresh agents answered four questions about small made-up projects, with and without 2.1.1, on a strong model (Opus) and a small one (Haiku). Blind scorers compared the answers.

- **Results:** no difference shown. Each side came first on two of four questions, on both models.
- **Flow:** the small model followed more of the wanted steps with the skill. The strong model followed most of them without it.
- **What went wrong anyway:** false statements in side details (a date, a count, "every order"), and advice that nobody had tried.
- **What nobody used:** the explicit Bayesian update.

## 3. What changed in 3.0.0, and why

| Change | Reason |
|---|---|
| Three layers became six steps | The old text gave the same rules up to three times: in the layers, in the quick procedure and in the list of mistakes |
| The Bayesian method is gone. A range with its basis stays | No answer to the data question used the method. The ranges did the job |
| Step 1 includes older claims from the conversation, also the agent's own | A real failure: an agent repeated three times that a fix might not be live, and the build time showed that it was |
| Step 4, "Try your advice", is new | The first draft of 3.0.0 did not have it. A small model then found every fault and still gave steps that would have broken a later job |
| Step 6, "Check the draft", is a round of its own | False statements were in the details next to the tested finding. As one short rule in the first draft, it changed nothing |
| The four grades stay | `/skill-craft`, `/human-agent-proof-ready` and others use them |

No new outside research was done for this rewrite. Every change comes from the test runs or from the owner's corrections.

## 4. Test results of 3.0.0

Five questions, one answer for each model and version. The fifth question was new: a status at the end of a two-day conversation in which some earlier claims were wrong or out of date. The text was finished before its author saw the answer key of that question.

| | Opus, none | Opus, 2.1.1 | Opus, 3.0.0 | Haiku, none | Haiku, 2.1.1 | Haiku, 3.0.0 |
|---|---|---|---|---|---|---|
| Key points in full (of 45) | 44 | 44 | 44 | 37 | 36 | 36 |
| False statements | 1 | 1 | 0 | 8 | 12 | 8 |
| Flow points followed (of 30) | 24 | 25 | 30 | 17 | 23 | 25 |
| Average tokens | 82,600 | 90,000 | 91,200 | 91,000 | 99,500 | 84,500 |

- **Opus:** 3.0.0 ranked above no skill on five of five questions and above 2.1.1 on four of five. Most of these were close calls (55 to 62% sure).
- **Haiku:** 3.0.0 ranked above no skill on two of five, and above 2.1.1 on two of five. Results are not better. The flow is.
- **Description:** on 16 short requests, Opus chose the skill correctly every time. Haiku missed one ("write a status for my manager") and never chose it wrongly.

These are single runs. They show large effects only. Do not quote them as rates.

## 5. Still open

- Haiku often skips steps 4 and 6. In four of five runs it did nothing more after it had written the answer. A skill is a request, not a lock.
- The first four questions shaped the text, so their results may flatter it.
- All test questions had files to check. Questions that need the web or a live system were not tested.
