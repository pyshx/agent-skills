---
name: no-slop
description: This skill should be used before writing a new helper, wrapper, or abstraction, and on a branch's diff before review or opening a PR, to catch design-level slop that line-level cleanup misses. It covers code that re-implements what a dependency or the repo already provides, error handling that hides failures or fails open, idioms from the wrong language era, leftover step or phase scaffolding, placeholder helpers, and one-caller wrappers. Triggers on "no slop", "check for slop", "design slop", "is there a library for this", "did I reinvent this", "review the diff for slop", or "slop is moving up the stack". Runs after pstack deslop.
---

# No slop

`deslop` cleans lines. This skill removes slop in the design: code that should not exist, or that exists in the wrong shape. Run `deslop` first and do not repeat its checks here.

Run check 1 before you write a new function, class, or module. Run all six on the diff before review.

## 1. Reuse first

For each new function, class, or module in the diff:

- Search the repo for the name and for the behavior (`rg` for the verb and the data it touches, not only the identifier).
- Read the declared dependencies (lockfile, `pyproject.toml`, `package.json`, `go.mod`). For each one that covers the domain, check its docs or source for the operation.
- Check the standard library for the language version the repo declares.

When something already does the job, delete the hand-written code and call it. Keep a local version only when it differs in a way the caller needs, and name that difference in the PR.

## 2. Errors fail loudly or closed

- Catch the specific error you can handle. Let the rest propagate.
- Never catch programming errors (`KeyError`, `TypeError`, `AttributeError`) beside I/O errors in one handler.
- No fallback that returns a default, an empty value, or `None` when the operation failed and the caller cannot tell.
- No coverage pragma on an error path. Test it or delete it.

A failure path that skips an authentication, authorization, or validation check is a security finding, not a style note. Report it under the security rules in force and fix it in its own change.

## 3. Idioms match the declared language version

Read the version from `pyproject.toml`, `.python-version`, `tsconfig.json`, `package.json` engines, `go.mod`, or the `Cargo.toml` edition. Use what that version offers. Python 3 has no `class X(object)`, `type(x) == T`, `%` formatting, or `return None, err` tuples; raise instead of returning an error. TypeScript has no `any` escape and no `var`.

## 4. No leftover scaffolding

- No names or comments that refer to how the code was built: steps, phases, parts, checkpoints, tickets (`step3`, `part1_compat`, `checkpoint2`).
- No compatibility shim that nothing calls. Check with `rg` before keeping one.
- No parser, flag, or branch for an input the spec never mentions.

## 5. No placeholder code

No helper that returns a constant, a body of `pass`, a `TODO` or `FIXME`, `NotImplementedError` on a reachable path, or a factory that only wraps a constructor. Finish it or delete it.

## 6. Design

- Inline a wrapper with one caller.
- Replace an error-factory function that only builds an error with the error itself.
- Merge duplicated blocks. When two copies differ, find out which one is right; drift often means one copy lost a guard.
- When the diff adds a module or a public API, also run `pstack:thermo-nuclear-code-quality-review`.

## The scanner

Run the scanner on the branch for the mechanical part of checks 2 to 5:

```sh
python3 <this skill>/scripts/slop_scan.py            # merge base with origin/HEAD, else main
python3 <this skill>/scripts/slop_scan.py --base origin/develop
```

It reads the lines the branch adds, committed and uncommitted. Untracked files are not in the diff, so commit or `git add -N` them first. For each language in the diff it runs the language's linters on the changed files only, with a fixed rule selection and no network access, and keeps hits on added lines. Regex rules then cover what no linter checks (step and phase names, coverage pragmas, placeholders, TODOs) and stand in for a linter that did not run. Each hit prints as `path:line source:rule  message`.

A linter that is not installed, fails, or cannot parse a file prints `not performed: <tool>: <reason>` on stderr. That is not a pass. Exit codes:

- `0`: no hits, and every linter ran.
- `1`: at least one hit.
- `2`: no hits, but at least one check was not performed.

Write each `not performed` line into the verification record as a Not performed row with its reason. `--no-linters` runs the regex rules alone; `--diff-file` scans a saved diff.

For each hit, fix it or write a one-line reason it stays (for example, `raise NotImplementedError` in an abstract base method). Put the reasons in the review notes, not in code comments. Checks 1 and 6 need judgment; the scanner does not cover them.

## Per-language rules

Load a reference only for the languages in the diff. Each lists the linter rules the scanner selects, the judgment checks no linter sees, and the regex rules, with sources.

- Python (`.py`, ruff): [references/python.md](references/python.md)
- Go (`.go`, golangci-lint): [references/go.md](references/go.md)
- Rust (`.rs`, cargo clippy): [references/rust.md](references/rust.md)
- TypeScript and JavaScript (`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.astro`, eslint): [references/typescript.md](references/typescript.md)
- Swift (`.swift`, swiftlint): [references/swift.md](references/swift.md)
- SQL (`.sql`, sqlfluff): [references/sql.md](references/sql.md)
- Terraform (`.tf`, tflint): [references/terraform.md](references/terraform.md)
- Shell (`.sh`, `.bash`, shebang scripts, shellcheck): [references/shell.md](references/shell.md)
- GitHub Actions (`.github/workflows/*.yml`, actionlint and zizmor): [references/github-actions.md](references/github-actions.md)

## Report

List what you replaced with an existing call, what you deleted, each scanner hit you kept with its reason, each check the scanner did not perform, and any security finding from check 2.
