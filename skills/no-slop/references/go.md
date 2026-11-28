# Go

Linter: golangci-lint v2, run per module on the package directories of changed files, with a temporary config that holds the settings below. Linters the local binary does not list in `golangci-lint help linters` are dropped with a note (2.3.0 lacks `modernize`). A `typecheck` issue means the package does not build; the file is reported as not performed. Linter list: https://golangci-lint.run/docs/linters/. Settings: https://golangci-lint.run/docs/linters/configuration/. revive rules: https://raw.githubusercontent.com/mgechev/revive/master/RULES_DESCRIPTIONS.md.

| Rule | Catches | Check |
|---|---|---|
| errcheck (check-blank, check-type-assertions) | unchecked errors, including `x, _ := f()` | 2 |
| errorlint | `fmt.Errorf` without `%w`; `==` on errors instead of `errors.Is`/`As` | 2, 3 |
| nilerr | returns nil after checking `err != nil` | 2 |
| nilnil (detect-opposite) | `return nil, nil` | 2 |
| wrapcheck | errors from other packages returned without context | 2 |
| forcetypeassert | `v := x.(T)` that panics | 2 |
| revive:deep-exit | `os.Exit` or `log.Fatal` outside `main` and `init` | 2 |
| revive:empty-block | empty blocks | 2, 5 |
| godox | TODO, FIXME, BUG, HACK, XXX | 5 |
| unused, ineffassign | dead declarations and assignments | 4 |
| unparam, revive:unused-receiver, iface | parameters that never vary, methods that ignore the receiver, interface pollution | 6 |
| usestdlibvars, exptostd | literals for `http.MethodGet` and friends; `golang.org/x/exp` calls now in the stdlib | 1 |
| modernize | hand loops for `slices.Contains`, `min`/`max`, `strings.Cut`, `interface{}` | 1, 3 |
| copyloopvar, intrange, revive:use-any, revive:redundant-test-main-exit | pre-1.22 loop copies, index loops, `interface{}`, `os.Exit(m.Run())` | 3 |
| revive:unnecessary-format, use-errors-new, use-fmt-print | `fmt.Sprintf("x")`, `fmt.Errorf("static")`, builtin `println` | 3, 4 |
| gocritic (unlambda, singleCaseSwitch, unnecessaryDefer, sloppyTypeAssert) | `func(x) { return f(x) }` wrappers, one-case switches | 6 |

## Judgment checks

1. Errors logged and dropped, or replaced with a zero value. "Do not discard errors using `_` variables." https://go.dev/wiki/CodeReviewComments#handle-errors, https://go.dev/doc/effective_go#blank
2. In-band error values such as `-1` or `""`; return `(T, error)` or `(T, bool)`. https://go.dev/wiki/CodeReviewComments#in-band-errors
3. An interface declared next to its only implementation "for mocking". "Do not define interfaces before they are used." https://go.dev/wiki/CodeReviewComments#interfaces
4. `panic` as error handling in library code. https://go.dev/wiki/CodeReviewComments#dont-panic, https://go.dev/doc/effective_go#panic
5. A `Context` stored in a struct instead of passed as the first parameter. https://go.dev/wiki/CodeReviewComments#contexts
6. `GetOwner()` where `Owner()` is idiomatic; `ToString` instead of `String`. https://go.dev/doc/effective_go

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `go/placeholder-panic`, `go/ioutil`, `go/log-and-continue`.
Only when golangci-lint did not check the file: `todo`, `go/blank-error`, `go/interface-empty`, `go/errorf-v`.
