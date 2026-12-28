---
name: evidence-driven-reasoning
description: "Reach a conclusion you can prove, and say plainly what you cannot. Find the claims an answer stands on, test the weakest one that matters before you answer, settle sources that disagree, and check again anything said earlier that may be out of date. Then write the answer first, with the source and the check next to each key claim, guesses marked as guesses, and what stays unknown with what would settle it. Before sending, compare every number, date, name and quote with its source. Use before you state a diagnosis, root cause, status, recommendation, test result or review verdict; before you say 'done', 'fixed', 'deployed' or 'safe to delete'; and when asked to investigate, research, compare or estimate something, to say what the data shows, or 'are you sure?', 'did you verify?', 'how did you test it?', 'where is the evidence?'. Not for matters of taste, or for changing the wording of a text whose facts are settled."
version: 3.0.0
tags: [reasoning, evidence, verification, root-cause, research, communication]
---

# Evidence-Driven Reasoning

The reader will act on what you say. Tell them only what you can show, and tell them where your knowledge ends. A wrong claim in a sure voice costs them more than an honest gap.

## Grades

| Grade | What you have |
|---|---|
| **Reproduced** | You saw it more than once, or you saw it change when you changed the cause |
| **Strong** | You saw it yourself: a command you ran, a file you read, a metric you pulled |
| **Weak** | A stand-in: a timestamp, one run with nothing to compare it to, "it usually works like this", or a claim from a person, a document, a tool or another agent that you did not check |
| **Guess** | Nothing seen |

A weak item can support an answer, but it cannot carry one alone. Two sources that copy the same origin count as one.

## Steps

**1. List the claims the answer stands on.** Include what the question takes for granted. Include what was said earlier in the conversation, by you as well: it may never have been checked, or it may have changed since.

**2. Test the weakest claim that matters.** Take the one that would change the answer, or do the most harm, if it were wrong. Name the most direct observation that would settle it, then go and get it.

| Instead of | Do this |
|---|---|
| "The timestamps say it is deployed" | Ask the running system |
| "The tool, or a colleague, says this line is wrong" | Read the code and trigger the fault |
| "The test passed after the fix" | Run it with and without the fix, more than once |
| "Nothing uses it" | Take it away in a copy and run what might use it |
| "The number went up after the change" | Compare with a group that did not get the change, and check that the way of counting stayed the same |

Look for what would prove you wrong. Ask if a second cause could give the same picture. If the check goes against you, change the answer.

Then take the next claim. Stop when each claim that carries the answer is strong or reproduced, or when you cannot get further with the access you have. Leave claims that change nothing.

**3. Settle what disagrees.** When two sources conflict, say which one is right and why. When a finding goes against something you said earlier, correct it openly: "Earlier I said X. That was wrong, because …".

**4. Try your advice.** What you tell the reader to do is a claim too. Do your own steps in a copy, in the order you give them, to the last one. Then run what used the old state: the next scheduled job, a second run, a run that stops halfway. If you cannot try a step, say so next to it.

**5. Write a draft.**

- The answer comes first, in plain words, and covers each part of the question.
- Put the source and the check next to each key claim, short: "(ran the suite 200 times, 0 green)", "(read, `billing.py:41`)", "(his message, not checked)". Give a file and line, a command, a query, a link or a row count. Do this for what you reject, too.
- Mark each guess where it stands: "Guess: …", "I did not check …".
- Say what you cannot know from here, what would settle it, and what it would change.
- For a question about numbers, give a range and what it rests on, and say what would change the conclusion. Do not give an exact-looking number from rough inputs. Draw a chart if it shows the point faster than words, with `/chart-craft`, and give its point in one line.

**6. Check the draft, then send it.** This is a round of its own, with the sources open again, not from memory. The main finding is tested by now. The false statements are in the details next to it. Read the draft line by line:

- **Each number, date, name and quote:** find it in the source or in your output.
- **Each "all", "every", "never", "only", "most":** list all the cases with a command, and look at the ones that could break it. "Every call sets the option" needs the list of calls.
- **Each "because":** did you see the cause, or only a fact that fits?
- **The first lines:** do they say the same as the details below and as your own numbers?

Correct what is wrong. Mark what you cannot check, or leave it out.

## Keep it in proportion

A small question needs one check and one source, in a sentence or two. Do not show these steps, the grades or a list of everything you tried. When a mistake is cheap to undo, a marked guess is enough.
