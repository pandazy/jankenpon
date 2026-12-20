---
name: jest-import-mock
description: Mock a module's exports in Jest (or Vitest) the reliable way. Create each mock with jest.fn() inside the jest.mock() factory, reach it in tests with jest.mocked(), set default return values in beforeEach, and override them per test. Covers named exports, default exports, partial mocks that keep the real exports (jest.requireActual), async functions, classes and their instances, and the Vitest equivalents. Explains the mistakes this avoids, such as a mock variable that is not the real mock, mutable closures, factory variables used before they exist, and defaults that a reset removes. Use when writing or fixing unit tests that mock an imported function, hook, class, client or module, or when a mock "is not called", returns undefined, or leaks between tests.
version: 2.0.0
tags: [jest, vitest, testing, mocking, typescript, javascript, unit-tests]
---

# Jest import mocks

## The rule

The mock that your code under test calls is the `jest.fn()` created **inside** the `jest.mock()` factory.
Don't make your own copy. Import the real name, and use `jest.mocked(name)` to get that same mock,
with its types.

## The pattern

The examples use a small app: `api.ts` exports `fetchUser` (async), `formatName` and `API_VERSION`.
`clock.ts` has a default export, `now()`. `Logger.ts` exports a class.

### 1. Import the real names

```ts
import { fetchUser } from "./api";
import now from "./clock";
import { Logger } from "./Logger";
import { greet } from "./greeting"; // the code under test
```

### 2. Mock the modules

```ts
jest.mock("./api", () => ({
  ...jest.requireActual("./api"), // keep the exports you don't mock (formatName, API_VERSION)
  fetchUser: jest.fn(),
}));

jest.mock("./clock", () => ({ __esModule: true, default: jest.fn() })); // a default export

jest.mock("./Logger"); // automock: the class and every method become jest.fn()
```

Leave out `...jest.requireActual(...)` to mock the whole module.

### 3. Set defaults in `beforeEach`

```ts
const aUser = { id: "u1", name: "Ada" };

beforeEach(() => {
  jest.mocked(fetchUser).mockResolvedValue(aUser);
  jest.mocked(now).mockReturnValue(1000);
});
```

Set defaults here, not in the factory. `jest.resetAllMocks()` and the `resetMocks` config option remove
every return value and implementation, including the ones a factory set. `beforeEach` puts them back
before each test.

### 4. Override for one test

```ts
it("greets another user", async () => {
  jest.mocked(fetchUser).mockResolvedValueOnce({ id: "u2", name: "Grace" });
  await expect(greet("u2")).resolves.toBe("Hello GRACE at 1000 (v2)");
});
```

Use the `...Once` forms (`mockReturnValueOnce`, `mockResolvedValueOnce`, `mockImplementationOnce`) for
one call. Use the plain forms for the rest of the test. A small helper keeps long overrides readable:

```ts
const givenUser = (name: string) =>
  jest.mocked(fetchUser).mockResolvedValue({ id: "x", name });
```

### 5. Assert on calls

```ts
expect(fetchUser).toHaveBeenCalledWith("u1");
expect(jest.mocked(fetchUser).mock.calls).toHaveLength(1);
```

When the mock returns an object, `mock.results[i].value` is the object that call returned:

```ts
const client = jest.mocked(createClient).mock.results[0]?.value;
expect(client.send).toHaveBeenCalled();
```

### 6. Classes and their instances

After `jest.mock("./Logger")`, the class is a mock constructor. Its instances are in `mock.instances`:

```ts
const logger = jest.mocked(Logger).mock.instances[0];
expect(Logger).toHaveBeenCalledWith("[greeting]");
expect(logger.info).toHaveBeenCalledWith("greeted u1");
```

`jest.clearAllMocks()` and the `clearMocks` option empty `mock.instances` too. If the code under test
creates its instance when it is imported, save the instance before anything clears the mocks.

## Why it works

- Jest moves every `jest.mock()` call above the imports. The factory runs once, when the module is
  first imported, so the `jest.fn()` it returns **is** the mock every importer gets.
- `jest.mocked(fetchUser)` gives back that same function, typed as a mock of `fetchUser`. TypeScript
  then checks your return values. For example, `mockReturnValue(42)` fails to compile when the function
  returns `Promise<User>`.
- Changing it (`mockReturnValue`, `mockImplementation`) changes what every caller gets, with no
  variables shared between the factory and the tests.

## Mistakes to avoid

| Don't | What goes wrong | Do instead |
|---|---|---|
| `const mockFn = jest.fn(); jest.mock("./api", () => ({ fetchUser: jest.fn() }))` | `mockFn` is a different function. The code never calls it, so its assertions always fail. | `jest.mocked(fetchUser)` |
| `const fake = jest.fn(); jest.mock("./api", () => ({ fetchUser: fake }))` | The factory runs before `fake` exists, so the import throws ("Cannot access before initialization"). | Create `jest.fn()` inside the factory. |
| `let value = ""; jest.mock("./api", () => ({ fetchUser: () => value }))` | A mutable closure: it is hard to follow, it is not reset between tests, and you can't assert on calls. | `jest.fn()` in the factory, `mockReturnValue` in the test. |
| `jest.mock("./api", () => ({ fetchUser: () => aUser }))` (a plain function) | You can't override it per test or assert on calls. | `jest.fn()` |
| Defaults only in the factory, with `resetMocks` on | After the first reset, the mock returns `undefined`. | Set defaults in `beforeEach`. |
| `{ default: jest.fn() }` for a default export, without `__esModule: true` | With a Babel or TypeScript transform, the import gets the whole object instead of `default`. | Add `__esModule: true`. |
| `as any` on the factory or the mock | It hides type errors in your fake data. | `jest.mocked(...)`. Cast only the fake value, and only if you must. |

## Variations

- **Spy on an object you can reach.** For an export that is an object with methods, such as a
  singleton client, `jest.spyOn(client, "send").mockResolvedValue(...)` is enough. Undo it with
  `mockRestore()` or the `restoreMocks` option. This does not work on a module's own named exports
  under native ES modules, so use `jest.mock` for those.
- **Native ES modules** (no Babel or TypeScript transform to CommonJS). `jest.mock` is not moved above
  `import` statements. Use `jest.unstable_mockModule("./api", () => ({ fetchUser: jest.fn() }))`, then
  load the modules with `await import(...)` after it.
- **Values shared with the factory.** If a factory really needs an outer value, it may only use
  variables whose names start with `mock`, and only inside functions that run later. Prefer setting the
  value in `beforeEach` instead.

## Vitest

The same pattern works with the `vi` names:

```ts
vi.mock(import("./api"), async (importOriginal) => ({
  ...(await importOriginal()),
  fetchUser: vi.fn(),
}));
vi.mock(import("./clock"), () => ({ default: vi.fn() }));

beforeEach(() => {
  vi.mocked(fetchUser).mockResolvedValue(aUser);
});
```

- `vi.mock` is moved above the imports, like `jest.mock`.
- `importOriginal` takes the place of `jest.requireActual`.
- To share a value with the factory, create it with `const { x } = vi.hoisted(() => ({ x: ... }))`.

## Checklist

- [ ] Each mocked export is a `jest.fn()` created inside its `jest.mock()` factory.
- [ ] Tests reach mocks only through the imported name or `jest.mocked(name)`.
- [ ] Default return values are set in `beforeEach`.
- [ ] Per-test changes use the `...Once` forms or are set inside that test.
- [ ] Partial mocks spread `jest.requireActual` (or `importOriginal` in Vitest).
- [ ] No `as any` on mocks, and no mutable variables read by a factory.
