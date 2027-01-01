---
name: critical-research
description: "Research a question, reach a conclusion, then put that conclusion through a critique before the user relies on it. A first conclusion is built with evidence-driven-reasoning, a separate critic attacks it with devils-advocate, and each critique is checked and accepted, rejected or left open. Accepted ones change the conclusion, rejected ones are shown with the reason, and the user is asked whether to run another round. Use when the answer is a conclusion or recommendation that has to be researched: 'research X and tell me what to do', 'which one should we pick?', 'does X really work?', 'what does the evidence say about X?', 'look into this and give me your conclusion', or when the user asks to challenge, criticize and then improve the agent's own research. Not for looking up one fact, for finding the cause of a bug or checking a status (evidence-driven-reasoning), for attacking a claim the user made (devils-advocate), or for matters of taste."
version: 1.1.0
tags: [research, evidence, critique, conclusions, decision, devils-advocate]
---

# Critical Research

The user gets a conclusion that has already been attacked, and sees what the attack changed and what it did not. `/evidence-driven-reasoning` builds the conclusion, `/devils-advocate` attacks it, and you judge between them.

## Steps

**1. Research and conclude.** Follow `/evidence-driven-reasoning` up to and including its check of the draft. Write down the first conclusion in one to three sentences, the claims that carry it, and the source of each. Keep this version: the report compares against it.

**2. Get the critique from a separate critic.** Start a fresh subagent and tell it to follow `/devils-advocate`. Give it the user's question, the conclusion, the claims that carry it, and the sources as links or paths. Leave out how you got there and which parts you doubt or trust: a critic who has read your reasoning tends to repeat it. Ask for numbered points with their evidence. It may look for sources of its own, and it must not change anything.

If you can't start a subagent, do the attack yourself, with the sources open again, and say so in the report.

**3. Judge every point.** A critique is a claim too, and it can be wrong. Decide by a check, not by how convincing it sounds: open the source it names, run the numbers, or test the step in the logic.

| Verdict | When | What follows |
|---|---|---|
| **Accepted** | The check confirms it, and it touches the conclusion, its certainty or its limits | Change the conclusion |
| **Rejected** | The check shows that it is false, it does not apply to this user's case, or it is true and changes nothing | Keep the conclusion, and give the reason |
| **Open** | You can't settle it from here | Lower the certainty if it matters, and say what would settle it |

Two mistakes to watch for: giving in to a point because it is well put, and defending the conclusion because it is yours. "I still think so" is not a reason to reject, and "fair point" is not a reason to accept. There is no quota: accepting all or none is fine if the checks say so.

**4. Revise.** Make each change that an accepted point calls for, and no others: a narrower claim, a lower certainty, a new condition, or a different answer. If the main claim fell, go back to step 1 for the part that is missing instead of patching the sentence. Then read the new conclusion as a whole: do its parts still agree, and is every new statement checked like the old ones?

The new conclusion must work on its own, because the user may act on it and skip the rest of the report. A cost, risk or limit from an accepted point belongs in it, not only in the list of changes. A critique often turns a clear answer into "it depends". If it depends on something that only the user knows, still say what to do when they can't find out, and why.

**5. Report**, in the shape below, and ask about another round. Use `/crystal-clear` for the wording, but keep every part of the report, every critique and every limit.

## The report

1. **Conclusion:** the revised one, answer first, with the evidence next to each key claim and how sure you are.
2. **What the critique changed:** the first conclusion in one line, then each accepted point with what it changed. If nothing changed, say so.
3. **Rejected critiques:** each one with the reason and the check behind it, one or two lines each.
4. **Open points:** each one with what would settle it. Skip this if there are none.
5. **Another round?** Ask whether to go through the critique again. Say in one line what a new round would attack and whether you think it is worth it.

Every point of the critic appears once. Put points with the same answer together in one line.

## Another round

If the user says yes, run steps 2 to 5 again on the **revised** conclusion, with a new critic. Give it the points that are already settled, each with its verdict and reason, and ask it to attack the parts that changed, the reasons for the rejections, and what nobody has looked at yet. A settled point comes back only with new evidence. If the user names a doubt of their own, it goes to the critic first.

The report of a later round covers that round only, below the full current conclusion. Most of the gain comes in the first rounds: when a round changes nothing that matters, say so and advise to stop. The user decides.

Never start another round without a yes. If nobody can answer, such as in a scheduled job, stop after the first round.
