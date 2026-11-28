# Python

Linter: ruff, run with `--isolated` so results do not depend on the repo's config. The scanner passes `--target-version` from `requires-python` in `pyproject.toml`; without one, ruff's default applies and the UP rules may flag syntax the repo's oldest Python cannot use. Rules from https://docs.astral.sh/ruff/rules/.

| Rule | Catches | Check |
|---|---|---|
| E722 | bare `except:` | 2 |
| BLE001 | `except Exception` that neither re-raises nor logs the traceback (https://docs.astral.sh/ruff/rules/blind-except/) | 2 |
| S110, S112 | handler that only passes or continues (https://docs.astral.sh/ruff/rules/try-except-pass/) | 2 |
| TRY002, TRY004 | `raise Exception(...)`; wrong exception type after an isinstance check | 2 |
| TRY203 | handler that only re-raises (https://docs.astral.sh/ruff/rules/useless-try-except/) | 6 |
| TRY300 | `return` inside `try` (https://docs.astral.sh/ruff/rules/try-consider-else/) | 2 |
| TRY400, TRY401 | `logging.error` in a handler drops the traceback; redundant exception in `logging.exception` | 2, 3 |
| B904 | re-raise inside `except` without `from` | 2 |
| UP | old-Python idioms: `object` base, `List[...]`, `Optional`, `%` formatting, deprecated imports | 3 |
| SIM110, PIE807, PIE810 | hand-written `any()`/`all()`, `lambda: []`, chained `startswith` | 1 |
| PERF401, PERF402, PERF403 | hand-written list, copy, and dict loops | 1, 3 |
| SIM102, SIM108, SIM118, RET501, RET503, RET504, RET505, PLR1711, PLW0120 | ceremony that adds lines without meaning | 3, 6 |
| PIE790 | `pass` left in a body that has statements | 5 |
| ERA001 | commented-out code (https://docs.astral.sh/ruff/rules/commented-out-code/) | 4 |
| FIX001 to FIX004 | TODO, FIXME, XXX, HACK | 5 |
| FBT001, FBT002 | boolean positional parameters that split one function into two | 6 |

Left out on purpose: SIM105 rewrites a swallowed error into `contextlib.suppress`, which still swallows it (https://docs.astral.sh/ruff/rules/suppressible-exception/). TD001 to TD007 check TODO formatting, so they reward a tidy placeholder. PLR6301 and RUF029 are preview rules.

## Judgment checks

1. Hand-rolled stdlib: chunking loops for `itertools.batched` (3.12+), sliding pairs for `itertools.pairwise` (3.10+), running totals for `accumulate`. Respect the repo's minimum Python. https://docs.python.org/3/library/itertools.html
2. Wide `try` blocks. PEP 8: "limit the `try` clause to the absolute minimum amount of code necessary." https://peps.python.org/pep-0008/
3. Fail-open fallbacks: `except SomeError: return None` or `return {}`, so the caller cannot tell failure from an empty result. BLE001 misses this when the exception is narrow. https://docs.astral.sh/ruff/rules/try-except-pass/
4. Comments that narrate the plan ("# Step 2: parse") or contradict the code. https://peps.python.org/pep-0008/
5. A new helper, logger, or config loader beside the one the module already uses. "Consistency within a project is more important." https://peps.python.org/pep-0008/
6. One-caller wrappers and classes whose only method could be a function. https://docs.astral.sh/ruff/rules/

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `py/not-implemented` (keep it only in an abstract method), `py/none-tuple`, `py/except-bug-types`, `py/placeholder-body`.
Only when ruff did not check the file: `todo`, `py/bare-except`, `py/swallow`, `py/broad-except`, `py/old-typing`, `py/object-base`, `py/percent-format`.
