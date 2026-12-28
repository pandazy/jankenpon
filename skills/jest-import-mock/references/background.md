# Background of jest-import-mock

For whoever changes this skill next. An agent that only runs the skill does not need this file.

## Origin

It began in April 2026 as a rule of one web project, after tests with two faults: a `jest.fn()` variable that was not the real mock, and a `let` variable that the factory read. Version 2.0.0 made it general and added Vitest. The source is the behaviour of the tools themselves, so every claim was tried instead of researched.

## Principles, agreed with the owner

1. The mock is the `jest.fn()` made inside the factory, reached through `jest.mocked()`.
2. Defaults are set in `beforeEach`. Since 3.0.0 the reset comes first.
3. No outside variables in a factory, and no `as any`.
4. New mocks follow the pattern. **Existing tests stay as they are unless the user asks** (owner, 2026-12-28).
5. General: no names or examples from a real project.

## What 3.0.0 changed (2026-12-28)

1,107 words became about 780.

- **Fault fixed:** 2.0.0 recommended the `...Once` forms. A `...Once` value that a test never uses goes to the next test. Neither `clearMocks` nor a new default in `beforeEach` stops that. `resetAllMocks()` does.
- **New:** leave existing tests alone; methods through the prototype; arrow-function methods, which automocking leaves out; instances made on import; modules that keep state; a type for `requireActual`, which `@jest/globals` needs; a reminder that the rules cover the mocks only, because one Haiku run with 2.0.0 tested less and reported no bug.
- **Cut:** "Why it works", the checklist, `jest.spyOn`, the table of mistakes (the ones that matter are rules now), and repeated examples.
- **Not added:** a call inside the same file never reaches the mock. All four runs of the check found that without help.

## Tried by running (Jest 29.7 and 30.5 with ts-jest, Vitest 4.1)

- The leak and its fix, on all three. The three ways to handle a class, on all three.
- `mock.instances[0]` is gone after a clear or a reset, and is the wrong object when the constructor returns another one.
- `resetAllMocks()` inside one `describe` also takes the factory defaults away from tests outside it that run later.
- `jest.resetModules()` makes new mocks, so a mock constructor that was set before it is lost. In Vitest the mocks stay. Importing the mocked module again works in both.
- `jest.resetAllMocks()` removes what a factory set. `vi.resetAllMocks()` keeps a function passed to `vi.fn(fn)`.
- In native ES modules `jest.mock` does nothing after a static import. `jest.unstable_mockModule` works.

## Tests

Six cases, Opus 5.6 and Haiku 5.5, one run per case, model and version: new Jest tests; a leaking `...Once`; a call inside the same file; a Vitest class made on import; an old-style file; a file whose old tests need the defaults of a factory. Fresh judges compared the answers without knowing the version.

- Against no skill: 11 of 12 better (4 clearly), 1 slightly worse (Opus, Vitest class: the setup was harder to follow).
- Against 2.0.0: 9 of 12 better (3 clearly), 1 tie, 2 slightly worse. In one of these, 2.0.0 won by rewriting the old mock and the old tests, which principle 4 rules out now.
- All 36 runs pass in random order. Within each case, all versions caught the same planted faults.
- With an unused `...Once` value planted in front (4 cases), the tests still passed in 8 of 8 runs. 2.0.0: 4 of 8. No skill: 5 of 8.
- Tokens: Opus 5% more than no skill and 3% fewer than 2.0.0; Haiku 6% and 2% more.
- Description: 14 of 14 on both models.

These are small tests. They show large effects only, so don't quote them as rates.

The last part of rule 5 (reset only your own mocks when the old tests need factory defaults) was corrected after these runs, and the sixth case ran again on both models: old tests unedited, all tests pass in random order, all planted faults caught. No judge compared those two runs.

Not tested: React hooks and components, a large real project, native ES modules by an agent, and the last sentence about `vi.resetAllMocks()`, which was added after the runs.
