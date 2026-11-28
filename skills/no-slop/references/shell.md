# Shell

Files: `.sh`, `.bash`, and files with no extension whose first line is a `sh`, `bash`, `dash`, `ksh`, or `zsh` shebang.

Linter: `shellcheck -f json1 -S style -o check-extra-masked-returns,check-set-e-suppressed,deprecate-which`, one file at a time, with `-s bash` or `-s sh` for a file without a shebang. The scanner filters to the codes below itself instead of using `--include`, because `--include` also hides SC1xxx parse errors, which turns an unparsable script into a silent pass. Under `set -e`, ShellCheck does not report SC2164. Flags: https://github.com/koalaman/shellcheck/blob/master/shellcheck.1.md. Optional checks: https://github.com/koalaman/shellcheck/wiki/Optional. Each code has a page at https://github.com/koalaman/shellcheck/wiki/SC<code>.

| Code | Catches | Check |
|---|---|---|
| SC2155 | `local x="$(cmd)"` masks the exit status | 2 |
| SC2312, SC2310, SC2311 | masked substitution status; functions where `set -e` is off | 2 |
| SC2164 | `cd` without `\|\| exit` | 2 |
| SC2251, SC2015, SC2320 | bare `! cmd`; `A && B \|\| C` as if-else; `$?` after echo | 2 |
| SC2181 | `if [ $? -ne 0 ]` instead of `if ! cmd` | 3, 2 |
| SC2115 | `rm -rf "$var/"*` with an empty var | 2, S |
| SC2086, SC2046, SC2068 | unquoted expansions | S |
| SC2294 | `eval` on arrays | S, 6 |
| SC2006, SC2230, SC2045 | backticks, `which`, `for f in $(ls)` | 3 |
| SC2116 | `$(echo foo)` | 6 |
| SC2034, SC2317, SC2269 | unused variable, unreachable command, self-assignment | 4 |
| SC2154 | variable used but never assigned | 5 |

## Judgment checks

1. A new script without `set -euo pipefail`, or with `set +e` around real work. No primary doc mandates the exact line; the Google guide says to "Use set to set shell options" and "Always check return values", and SC2310 to SC2312 show where `set -e` stops working. Justify its absence. https://google.github.io/styleguide/shellguide.html, https://github.com/koalaman/shellcheck/wiki/SC2312
2. `|| true`, `|| :`, or `2>/dev/null` on a command whose failure matters. No linter flags it. https://github.com/koalaman/shellcheck/wiki/SC2312, https://github.com/koalaman/shellcheck/wiki/SC2155
3. `curl` without `--fail`: "By default, curl does not consider HTTP response codes to indicate failure." Also `curl ... | sh`. https://curl.se/docs/manpage.html
4. Error messages on stdout, or an error branch that falls through to exit 0. "All error messages should go to STDERR." https://google.github.io/styleguide/shellguide.html
5. External tools where a builtin works, or a hand-rolled retry or argument parser where the repo has one. https://google.github.io/styleguide/shellguide.html, https://github.com/koalaman/shellcheck/wiki/SC2009
6. Scripts past 100 lines or with non-trivial control flow should move to a structured language. https://google.github.io/styleguide/shellguide.html

## Regex rules

Always: `step-comment` (also `echo "step 1"` banners), `scaffold-name`, `coverage-ignore`, `placeholder-string`, `sh/no-errexit` (new files only), `sh/errexit-off`, `sh/swallow`, `sh/curl-nofail`, `sh/pipe-to-shell`, `sh/chmod-777`, `sh/secret-echo`, `sh/placeholder`.
Only when shellcheck did not check the file: `sh/eval`, `sh/backticks`, `sh/which`, `sh/cd-unchecked`.
