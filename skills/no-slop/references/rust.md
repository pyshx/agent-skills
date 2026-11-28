# Rust

Linter: `cargo --offline clippy --message-format=json --all-targets --no-deps` per crate, with `-A clippy::all` and then `-W` for each lint below. Clippy compiles the crate; a build failure marks the crate's files not performed. Lint list: https://clippy.rust-lang.org/master/index.html (anchor `#<lint>`).

| Lint | Catches | Check |
|---|---|---|
| unwrap_used, expect_used | `.unwrap()` and `.expect()` | 2 |
| unwrap_in_result, panic_in_result_fn | unwrap or panic inside a function that returns `Result` | 2 |
| map_err_ignore | `map_err(\|_\| ...)` drops the source error | 2 |
| let_underscore_must_use, let_underscore_future, unused_result_ok | results and futures discarded | 2 |
| match_wild_err_arm | `Err(_) => panic!` | 2 |
| todo, unimplemented | placeholder macros | 5 |
| dbg_macro | leftover `dbg!` | 4 |
| unnecessary_wraps, unused_self, single_call_fn | always-`Ok` helpers, methods that ignore `self`, one-caller functions | 6 |
| manual_find, manual_flatten, manual_strip, manual_ok_or, manual_unwrap_or_default, manual_clamp, manual_div_ceil, manual_abs_diff, manual_split_once, manual_retain | hand-written versions of std methods | 1 |
| needless_range_loop, manual_let_else, legacy_numeric_constants | index loops, match where `let ... else` fits, `std::u32::MAX` | 3 |

`single_call_fn` and the restriction lints are noisy across a crate; the scanner keeps only hits on added lines.

## Judgment checks

1. unwrap, expect, or panic in a library path the caller cannot recover from, as opposed to tests, `main`, or a documented invariant. https://rust-lang.github.io/api-guidelines/documentation.html (C-QUESTION-MARK, C-FAILURE)
2. `Result<T, ()>`, `Result<T, String>`, or `Box<dyn Error>` from a library API. "Never use `()` as an error type." https://rust-lang.github.io/api-guidelines/interoperability.html (C-GOOD-ERR)
3. Fallible work in `Drop`; offer `close() -> Result`. https://rust-lang.github.io/api-guidelines/dependability.html (C-DTOR-FAIL)
4. Bespoke `to_x` or `convert_x` helpers where `From`, `TryFrom`, or `AsRef` fit. https://rust-lang.github.io/api-guidelines/interoperability.html (C-CONV-TRAITS)
5. `bool` or `Option` flag arguments where a type would carry the meaning. https://rust-lang.github.io/api-guidelines/checklist.html (C-CUSTOM-TYPE, C-VALIDATE)

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `todo` (clippy has no comment lint), `rust/unit-error`, `rust/try-macro`.
Only when clippy did not check the file: `rust/unwrap`, `rust/placeholder`, `rust/dbg`, `rust/map-err-ignore`, `rust/legacy-const`.
