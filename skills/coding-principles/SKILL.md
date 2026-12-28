---
name: coding-principles
description: "Basic principles for writing or changing any code: Occam's Razor (fewest assumptions and moving parts), KISS (the simplest thing that works), and non-intrusiveness (in an existing project, learn its patterns and style, follow them consistently, and ASK before changing anything that breaks the first two principles). Use whenever you write, edit, refactor, or review code — especially in a codebase you did not write."
version: 2.0.0
tags: [coding, principles, simplicity, kiss, occams-razor, consistency, style, refactoring]
---

# Coding Principles

Three rules for every change, large or small.

## 1. Fewest parts (Occam's Razor)

- Of two solutions that work, take the one with fewer new parts and fewer guesses.
- Add a layer, option, dependency or file only when the task needs it now. "We might need it later" is not a need.
- Explain a bug with the simplest cause that fits **all** the evidence.

## 2. Simplest code (KISS)

- Write plain code that a reader understands on the first read. Prefer what the language and the framework already offer.
- Remove code that your change leaves unused.
- Simple never means wrong: keep the error handling, the edge cases and the tests that the task needs.

## 3. Fit in

In code that already exists, you are a guest.

- **Read before you write.** Learn how nearby code handles names, structure, errors and tests, and look for a helper that already does the job.
- **Match it,** even where you would choose differently in a new project. Nobody should be able to tell which lines are yours.
- **Change only what the task needs.** No clean-ups, renames or reformatting on the way.
- **Finish the job.** Update the docs that your change makes incomplete, and say what a bug has already done, such as wrong amounts charged.
- **Ask before you change a pattern.** If the pattern your task builds on is needlessly complex or fragile, follow it anyway, and tell the user where it is (`file:line`), what is wrong with it and what would be simpler. If following it would cause a real problem, stop and ask. Change it only after a clear yes, and only what that yes covers.
- **Report bugs, not taste.** If you find a real bug outside the task, leave it and tell the user what goes wrong. Say nothing about other old code: not what you would write differently, and not what you checked and found fine.
