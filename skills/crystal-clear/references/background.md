# Background: crystal-clear

Read this only before you change the skill.

## How it started

The owner wanted every answer to be understood on the first read. Two known methods became the rules: ASD-STE100 for words and sentences, and the Feynman technique for understanding the subject first.

## Principles the owner decided on

- Both methods stay invisible: no method names, no "simple version", never two versions of one answer.
- The answer comes first.
- Correct before simple. Keep every fact the reader needs, and say plainly what is unknown.
- One word for one thing. Warnings come before the step.
- Code, commands, messages, numbers and names stay exact.
- The depth and the format are the ones the user asked for. Simple, never childish.
- Version 1.1.0: the skill is for text that people read, not for text that only agents read, and not for code.

## Who depends on it

`/github-dev-squad` (and its specific version) uses it for gate messages, reports and change descriptions, and other skills use it for their wording. They only name the skill, so its wording can change freely.

## What version 1.1.0 changes

Only the description and one matching line under "When to invoke". The writing rules are those of 1.0.0.

## Tests

Six tasks: an introduction for a new colleague, a bug summary for a whole company, two sets of printed instructions, a review description, and an answer to "I still don't get it". Opus and Haiku, one to three runs for each case, so only large effects count.

- **No skill against 1.0.0 (three tasks, ranked blind):** Opus 3 ties. Haiku 4 better, 1 tie, 1 clearly worse. The two clear wins were printed instructions, where warnings came before the step. It cost about 7% more tokens on Opus and 11% on Haiku.
- **A short version (523 words, ranked blind against 1.0.0):** 6 better, 6 worse, 4 ties.
- **The same version with its weak spots repaired (571 words):** 2 better, 7 worse (1 clearly), 5 ties. It used about 4% fewer tokens on Opus and 7% fewer on Haiku. Not adopted.
- **The new description:** both models chose the skill for 8 of 8 fitting requests, and for none of 8 others. With the old one, Haiku chose it for 4 of 6 and started it once for a subagent brief.

## Tried and rejected

- **"Leave out earlier attempts":** wrong for reviewers, who then suggest the same thing again.
- **"Put every check that can stop the work first":** Haiku still put the check after the installation in 8 of 8 texts, wherever the rule stood in the skill. One agent reported that it had moved the check, and it had not.
- **A line-by-line checklist at the end:** the agents mostly did not change the text after writing it.

## Still open

- On Haiku, code terms and pull request numbers still turn up in text for people who do not write code, and a late "do not start" check stays late. Read such texts before you send them, or use a stronger model.
- Not tested: a milder cut that removes only what the skill says twice.
