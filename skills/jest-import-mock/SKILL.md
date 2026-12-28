---
name: jest-import-mock
description: Mock a module's exports in Jest or Vitest so that the mock is the one the code calls, keeps its types and never leaks into the next test. Create each mock with jest.fn() inside the jest.mock() factory, reach it with jest.mocked(), and reset it and set its defaults in beforeEach. Covers named and default exports, partial mocks (jest.requireActual), async functions, classes and their instances, and Vitest (vi.mock, vi.mocked). Use when writing or fixing unit tests that mock an imported function, hook, class, client or module, or when a mock "is not called", returns undefined, or leaks between tests. Not for mock servers, end-to-end tests or tests in other languages.
version: 3.0.0
tags: [jest, vitest, testing, mocking, typescript, javascript, unit-tests]
---

# Jest import mocks

The mock that the code calls is the `jest.fn()` made **inside** the `jest.mock()` factory. Import the real name, and reach that mock with `jest.mocked(name)`.

```ts
import { fetchUser } from "./api";
import now from "./clock";
import { Logger } from "./Logger";
import { greet } from "./greeting"; // the code under test

jest.mock("./api", () => ({
  ...jest.requireActual<typeof import("./api")>("./api"), // keep the exports you don't mock
  fetchUser: jest.fn(),
}));
jest.mock("./clock", () => ({ __esModule: true, default: jest.fn() })); // default export
jest.mock("./Logger"); // a class: every method becomes a mock

beforeEach(() => {
  jest.resetAllMocks(); // first: drops what the last test left behind
  jest.mocked(fetchUser).mockResolvedValue({ id: "u1", name: "Ada" });
  jest.mocked(now).mockReturnValue(1000);
});

it("greets another user", async () => {
  jest.mocked(fetchUser).mockResolvedValue({ id: "u2", name: "Grace" });
  await expect(greet("u2")).resolves.toBe("Hello GRACE at 1000");
  expect(Logger.prototype.info).toHaveBeenCalledWith("greeted u2");
});
```

## Rules

1. **Reset, then set every default, in `beforeEach`.** A `...Once` value that a test never uses goes to the next test. `clearMocks` does not remove it, and neither does a new default. `resetAllMocks()` does. It also removes what a factory set, so put no defaults there. Skip the call if the config has `resetMocks: true`.
2. **Change a mock only inside the test that needs it,** with `mockReturnValue` or `mockResolvedValue`. Use the `...Once` forms only when calls in one test must differ.
3. **No outside variables in a factory:** no `const fake = jest.fn()` above it, and no `let value` that tests change.
4. **No `as any` or `as unknown as`** on a mock. `jest.mocked()` has the types.
5. **In an existing test file, use this pattern for the mocks you add, and leave the existing tests as they are** unless you were asked to change them. If an old mock stands in the way, change only that mock, so that the old tests still pass unedited, and say so. If the old tests need what a factory set, don't call `resetAllMocks()` anywhere in the file, because it stays gone for every test that runs later. In your own `describe`, call `mockReset()` on the mocks you added. Give a shared mock its old answer back in `afterEach` if you change it.

These rules cover the mocks only. Test every branch, limit and error of the code as you would without them, and tell the user about bugs you notice in it.

## Classes

- **Normal methods:** set and check them through the prototype, `jest.mocked(Logger.prototype.info)`. This works for every instance, also for one that the code makes when it is imported.
- **Arrow-function methods** (`send = async () => …`) are not on the prototype, so `jest.mock("./Client")` leaves them out. Declare `const send = jest.fn<…>()` in the test file, set its default in `beforeEach`, and give the class a mock constructor there:

  ```ts
  jest.mocked(Client).mockImplementation(function (this: Client) {
    this.send = send;
    return this;
  });
  ```

- **An instance made on import** exists before `beforeEach` runs, and a reset empties `mock.instances` and `mock.calls`. Save what you need at the top level of the test file: `const client = jest.mocked(Client).mock.instances[0];` or `.mock.calls[0]` for the arguments. Then set `client.send = …` in `beforeEach`.
- **A module that keeps state between calls** needs a fresh copy per test: in `beforeEach`, call `jest.resetModules()`, then `await import()` the mocked modules first and the code after them. In Jest the new copy has new mocks, so set the defaults on those.

## Vitest

The same, with `vi`: `vi.mock(import("./api"), async (importOriginal) => ({ ...(await importOriginal()), fetchUser: vi.fn() }))`. A default export needs no `__esModule`. `vi.resetAllMocks()` removes return values, but keeps a function that was passed to `vi.fn(fn)`. A mock that is called with `new` needs a `function` or a class, not an arrow function. To share a value with a factory, use `vi.hoisted()`.

## Native ES modules in Jest

Without a transform to CommonJS, `jest.mock` is not moved above the imports. Use `jest.unstable_mockModule(...)`, then `await import(...)`.

Read `references/background.md` only before you change this skill.
