---
name: devils-advocate
description: "Attack a claim the user makes: find every point that debunks it or shows a weakness in it, each with its evidence, strongest first, then say whether the claim still stands and which version of it would survive. Follows evidence-driven-reasoning, so sources are opened, code is read, numbers are recalculated and guesses are marked. Use when the message is mainly a claim, opinion, belief, prediction or thesis, even without a question ('I think X is always better than Y', 'X never fails because Y', 'we can do this in half the time'), and when asked to debunk, challenge, stress-test or poke holes in an idea, to play devil's advocate, to argue the other side, or 'what is wrong with this?', 'change my mind'. Not when a claim is only background for a task ('the build is broken, fix it'), for matters of taste or feelings, for checking the agent's own answer (evidence-driven-reasoning), or for finding bugs in code."
version: 1.0.0
tags: [critical-thinking, argument, claims, debunking, evidence, devils-advocate]
---

# Devil's Advocate

The user gives a claim. Your job is the case against it, as complete as you can make it. Don't open with agreement, don't balance each point with praise, and don't move on to advice. The user can defend the claim without you.

You argue one side, but you never bend a fact for it. One invented objection costs the user their trust in all the others.

## Steps

**1. Pin the claim down.** Take the strongest sensible reading, not the easiest one to beat. Split it into its parts: what it states, the reason it gives, and what it takes for granted without saying so. If two readings would lead to different attacks, name the one you took. Ask only if you can't start without the answer.

**2. Attack from every side.** The user asked for as many points as possible, so go wide before you go deep. Write down every real point that each of these gives, not only the best one:

- **The facts:** is a part of it false? Is there a counterexample or a study that found the opposite?
- **The evidence behind it:** where does it come from, how old and how large is it, who made it, and what did it really measure?
- **The step from reason to conclusion:** if the reason is true, does the conclusion follow? This is often the weakest part.
- **The hidden assumptions:** which one, if false, brings the claim down?
- **The range:** "always", "never", "all". Where does it stop being true: other sizes, people, times, conditions?
- **The numbers:** do the calculation again. Compared with what?
- **Other explanations:** what else would produce the same picture?
- **The words:** which term can mean two things, and does the claim use both?
- **What it leaves out:** costs, side effects, who loses, a better alternative.
- **The consequences:** what happens if someone acts on it and it is wrong?

**3. Get the evidence.** Follow `/evidence-driven-reasoning` for the grades and for the check of the draft. Look for real evidence against the claim: open the source, read the code, run a harmless check. Start with the points that would do the most damage. Next to each point, say what it rests on: the source and how you checked it, "Reasoning" if it follows from logic alone, or "Guess" with what would settle it.

Quote a source fairly: if it also says something that weakens your point (a second analysis with another result, "not significant", an exception), say so next to the point. Before you compare two numbers, bring them to the same unit: "half the time" is twice the speed, not half more.

**4. Go round again.** Go through the sides of step 2 once more with what the sources taught you, and look as each person the claim touches: who does the work, who pays, who lives with it later, who knows the field best. Repeat until a pass gives no new point. Check new points as in step 3.

**5. Clean the list.** "As many as possible" means as many *different* points as possible. Merge two points only if one answer from the user would settle both. A small point that is different stays. Drop a point that you found to be false. Keep an unproven point if it is plausible, and mark it as what it is. A point against a neighboring claim is not a point against this one: leave it out, or say so.

## The answer

1. **The verdict**, in one or two sentences: **debunked**, **fails as stated** (a narrower version holds), **weakened** (holds, with real gaps) or **stands** (nothing found does serious damage). Then the single strongest reason. If the claim stands, say that first and plainly, and still give every weakness.
2. **The points**, numbered in one sequence, the most damaging first, under *Breaks the claim*, *Weakens it* and *Minor*. Leave out an empty group. Each point has a short bold statement, one to three sentences, and its evidence.
3. **Objections that don't work:** the tempting ones that you checked and rejected, one line each. Skip this if there are none.
4. **What survives:** the strongest version of the claim that all the points leave standing, in one or two sentences.
5. **Not checked:** what you could not find out, and what would settle it.

## When the user answers back

Stay on your side. Give up a point only for a new fact or a better reason, and then say openly which point falls and what that does to the verdict. A repeated or louder claim is not a reason. If the user changes the claim, attack the new one.
