# Background: coding-principles

Read this only before you change the skill.

## Principles the owner decided on

- Fewest parts and fewest guesses (Occam's Razor), simplest code (KISS), fit into the existing project.
- "Simple never means wrong."
- A clear yes comes before any change to an existing pattern, and it covers that change only.
- Version 2.0.0: report a clumsy pattern only when the task builds on it. Report real bugs always. Lost on purpose: unasked hints about other messy code.
- Version 2.0.0: finish the job. Update the docs the change makes incomplete, and say what a bug has already done.

## Who depends on it

`/github-dev-squad` (and its specific version) sends its developers here, and the developer briefs repeat the core in two sentences. Change them together. `/coupling-cohesion-review` took its check for overbuilt code from it.

## Why version 2.0.0 is shorter

Version 1.0.0 (626 words) was compared with no skill on four small tasks, with Opus and Haiku. A reader who did not know which result had the skill preferred it three times, preferred "no skill" three times, and saw two ties. On Haiku, "ask before you deviate" had missed the pattern the task was built on, and had produced offers to clean up unrelated code.

## Tests of the short text

Five tasks: a new command, a new report on top of an overbuilt pattern, a new script, a bug with a wrong hint from the owner, and an unseen task in a second language. 32 runs, one to three for each case, so only large effects count.

- **First draft,** ranked blind. Against 1.0.0: 3 better, 2 worse, 4 ties, 1 split. Against no skill: 5 better, 2 worse, 2 ties, 1 split.
- **Second draft:** both Haiku runs of one task had said that a broken day count was fine. The words "not what you checked and found fine" stopped that (0 of 3).
- **Third draft:** one line restores "fewer guesses". Four runs.
- **Final text:** adds "Finish the job". Eight runs. Haiku updated the README in 3 of 3 runs of the unseen task (drafts two and three: 0 of 3), and said that fees had been charged too high in 3 of 3 runs of the bug task (0 of 2).
- Everything after the first draft was read by the author, not blind.
- **Clumsy pattern reported by Haiku:** 9 of 10 runs with the short texts, 0 of 2 with 1.0.0, 0 of 2 without a skill.
- **Offers to clean up unrelated code on Haiku:** 0 of 23 runs with the short texts, 3 of 4 with 1.0.0.
- **Tokens:** about the same as 1.0.0.

## Still open

- Haiku gets details of the past harm wrong at times. One run said the wrong fees could not be worked out from the data file, although the fixed fee command shows them.
- Haiku still overlooks some real bugs outside the task, and one run still had a line about old code it had left alone.
- The owner was away in every test, so "stop and wait for a yes" was never seen in a live conversation.
