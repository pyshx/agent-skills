# TypeScript and JavaScript

Files: `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.astro`.

Linter: eslint, from `node_modules/.bin` or `PATH`, never through `npx`. Without a repo `eslint.config.*`, the scanner runs the core rules below with `--no-config-lookup`; eslint then ignores `.ts`, `.tsx`, `.jsx`, and `.astro`, and those files are reported as not performed. With a repo config, the scanner adds the core rules with `--rule` and also reports the typescript-eslint rules below when that config turns them on. Typed rules need the repo's parser, `projectService`, and a tsconfig that includes the file (https://typescript-eslint.io/getting-started/typed-linting/). A core rule the local eslint does not know is dropped with a note (9.31.0 lacks `preserve-caught-error`, added in 9.35.0). CLI: https://eslint.org/docs/latest/use/command-line-interface.

| Rule | Catches | Check | Source |
|---|---|---|---|
| no-empty | empty blocks, including `catch {}` | 2 | https://eslint.org/docs/latest/rules/no-empty |
| no-useless-catch | `catch` that only rethrows | 6 | https://eslint.org/docs/latest/rules/no-useless-catch |
| preserve-caught-error | `throw new Error()` in a catch without `{ cause }` | 2 | https://eslint.org/docs/latest/rules/preserve-caught-error |
| no-warning-comments | TODO, FIXME, XXX, HACK | 5 | https://eslint.org/docs/latest/rules/no-warning-comments |
| prefer-const, no-var, prefer-object-has-own, no-useless-return, no-useless-assignment, no-useless-constructor | old-era JS and dead assignments | 3, 6 | https://eslint.org/docs/latest/rules/ |
| @typescript-eslint/only-throw-error | throwing non-Error values (typed) | 2 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/no-floating-promises | unhandled promises (typed) | 2 | https://typescript-eslint.io/rules/no-floating-promises/ |
| @typescript-eslint/no-misused-promises, use-unknown-in-catch-callback-variable | promises in conditions; `.catch((e: any) => ...)` | 2 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/no-unnecessary-condition | "just in case" guards on values that cannot be null | 6 | https://typescript-eslint.io/rules/no-unnecessary-condition/ |
| @typescript-eslint/no-unnecessary-type-assertion | casts the type already implies | 6 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/no-explicit-any | `any` escapes | 2 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/ban-ts-comment | `@ts-ignore`, `@ts-nocheck` | 2, 5 | https://typescript-eslint.io/rules/ban-ts-comment/ |
| @typescript-eslint/no-extraneous-class, no-useless-constructor | static-only classes, empty constructors | 6 | https://typescript-eslint.io/rules/no-extraneous-class/ |
| @typescript-eslint/no-empty-function | stub bodies | 5 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/prefer-nullish-coalescing, prefer-optional-chain, prefer-includes, prefer-for-of | `\|\|` defaults, `a && a.b`, `indexOf() !== -1`, index loops | 1, 3 | https://typescript-eslint.io/rules/ |
| @typescript-eslint/no-namespace, no-require-imports, return-await | `namespace`, `require()` in TS; `return-await` replaces the deprecated core `no-return-await` | 3 | https://typescript-eslint.io/rules/ |

Rules are named one by one instead of extending `strict-type-checked`, which is "not considered stable" under semver (https://typescript-eslint.io/users/configs/). `.astro` needs `eslint-plugin-astro` in the repo config (https://ota-meshi.github.io/eslint-plugin-astro/user-guide/).

## Judgment checks

1. Hand-rolled platform APIs: `JSON.parse(JSON.stringify(x))` where `structuredClone` works; a `reduce` grouping where `Object.groupBy` works. Check the runtime target first. https://developer.mozilla.org/en-US/docs/Web/API/Window/structuredClone, https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/groupBy
2. A catch that logs and returns a default; `no-empty` passes it. "It is very rarely correct to do nothing in response to a caught exception." https://google.github.io/styleguide/tsguide.html
3. An auth, permission, or config check that defaults to allow, or returns success when the call failed. https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html
4. Pass-through getters and setters; "Do not create container classes with static methods or properties for the sake of namespacing." https://google.github.io/styleguide/tsguide.html
5. `void promise()` satisfies `no-floating-promises` by default but leaves the rejection unhandled. https://typescript-eslint.io/rules/no-floating-promises/

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `ts/placeholder`, `ts/catch-noop`.
Only when eslint did not check the file: `todo`, `ts/empty-catch`, `ts/ts-ignore`, `ts/any`, `ts/var`.
