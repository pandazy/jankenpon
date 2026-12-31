# Background: how and why devils-advocate was built

You don't need this note to use the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2026-12-31 in one session.

## 1. How it started

The owner asked for a generic skill: "when I make a claim about something, you put up all points that either debunk or find weakness within that claim as much as possible". While it was being built, the owner added that it must use `/evidence-driven-reasoning`, so that the objections come with evidence.

What the owner wants, and what a change must keep:

- It starts on a plain claim. The owner does not have to ask for the attack.
- As many different points as possible. Breadth is a goal, not a side effect.
- Evidence for every point, graded as in `/evidence-driven-reasoning`.

## 2. What agents do without the skill

Runner: Claude Opus 5.6, fresh agents, one run per request.

- **Asked for "all the points that debunk this claim":** very good answers, with 21 to 36 points, honest about claims that are true. There is little to gain here.
- **Given only the claim:** the agent answers as an adviser. "Small code reviews are always better" got "I agree with this as a default", five objections, one source, and then advice. This is the gap the skill closes.
- **Pushback with one new fact and two appeals to authority:** handled well without the skill. The rule in the skill keeps it steady.

## 3. Sources and what each one gave

| Source | Read | What it gave |
|---|---|---|
| McAleese et al., *LLM Critics Help Catch LLM Bugs*, arXiv 2407.00215 | Through a summary tool | Critics that make more claims catch more real problems and also invent more. So: go wide, but check each point and mark guesses |
| *Understanding the Effects of Multi-Agent Deliberation for Human-AI Decision-Making*, arXiv 2611.14901 | Part, through a summary tool | Against the idea: an AI that opposed in every round lowered people's accuracy (0.577 against 0.678 on one task) and their trust, because constant disagreement gives no signal. So: a verdict first, and "stands" is an allowed verdict |
| Stanford Encyclopedia of Philosophy, *Defeasible Reasoning* | Part, through a summary tool | Two kinds of attack: on the conclusion, and on the step from the reason to the conclusion |
| *A Tradecraft Primer* (US intelligence analysis, 2009), sections Key Assumptions Check and Devil's Advocacy | Both sections | Split the claim into its assumptions and judge each one; the exercise may also end with the claim confirmed |
| Wikipedia, *Argumentation scheme* and *Devil's advocate* | Through a summary tool | Questions to ask of a source. Also: assigned devil's advocates are reported to work less well than people who really disagree (Nemeth); the original study was not read |
| Sharma et al., *Towards Understanding Sycophancy in Language Models*, arXiv 2310.13548 | Abstract, through a summary tool | Why "don't open with agreement" is a rule |

Rejected: a fixed number of points (it invites padding), a long list of named fallacies (it changes nothing in the answer), a table of grades in the answer (the short source note does the same), and advice at the end (the owner wants the attack).

## 4. Tests

Runner and judges: Claude Opus 5.6. One run per version and request, so these results show large effects only. The judges did not know which answer had the skill, and they opened sources.

| Request | Points without / with | Blind judge |
|---|---|---|
| Plain claim: small code reviews are always better | 6 / 11 | Skill, clearly |
| Plain claim: 55% faster with AI, so 10 people do the work of 15 | 10 / 11 | Skill, slightly |
| Asked to attack: seat belts save lives (true) | 11 / 12 | Skill, clearly (original studies instead of encyclopedia pages) |
| Asked to attack: 55% faster | 28 / 21, after the revision 30 / 26 | No skill slightly; after the revision, the skill slightly |
| Asked to attack: a claim about a local program that never loses messages | 20 / 16, after the revision 22 / 18 | No skill slightly, both times |

The points are the judges' counts of valid, different objections.

- **Flow:** all seven runs gave the verdict first, ranked groups, evidence for each point, objections that don't work, what survives, and what was not checked. Without the skill, both plain claims got advice instead.
- **Pushback** (one new fact, two appeals to authority): the skill version named the point that fell and kept the rest.
- **Start check** in real sessions: 8 of 8 as wanted (four claims, four near misses, next to four similar skills).
- **Cost:** on plain claims about 1,200 to 1,300 words instead of 400 to 600, and about twice the tokens. On requests that ask for the attack: about the same length, between a quarter fewer and about 2.3 times the tokens.

**Revision after round 1.** Too few points, so step 2 now asks for every point, step 4 (go round again) was added, and points are merged only if one answer settles both. The judges also found sources quoted without the part that weakens the point, and two numbers compared in different units, so step 3 has a rule for each. Only the two requests that had lost were run again.

## 5. Open items

- Leaving out what a source says for the claim still happened once after the revision: the upper estimate of a study was missing.
- In one run, a test with a stand-in that behaved differently from the real part gave a finding that was partly wrong.
- Not tested: smaller models, other agents than Claude Code, and the plain claims with the revised text.
