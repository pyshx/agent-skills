"""One entry per language: which files, which linters with which rules, which regex rules.

Rule selections and patterns come from the research cited in ../../references/<language>.md.
"""

import re
from pathlib import PurePosixPath
from typing import Callable, NamedTuple

from . import actionlint, clippy, eslint, golangci, ruff, shellcheck, sqlfluff, swiftlint, tflint, zizmor
from .regex import rule

# Bracketed letters keep this file's own patterns from matching themselves.
MARKERS = r"\b(?:TOD[O]|FIXM[E]|XX[X]|HAC[K])\b"


class Linter(NamedTuple):
    tool: object  # adapter module with NAME and run(files, root, rules)
    rules: object  # whatever that adapter's run() takes


class Language(NamedTuple):
    name: str
    reference: str
    matches: Callable[[str, str], bool]  # (repo-relative path, first line) -> bool
    linters: tuple
    rules: tuple


def by_ext(*exts):
    return lambda path, _first: PurePosixPath(path).suffix in exts


def shared(lead):
    """Rules every language gets; `lead` is the language's comment-leader regex."""
    return (
        rule("step-comment", rf"(?i)(?:{lead})\s*(?:MARK:\s*-?\s*)?(?:step|phase|stage|part)\s*\d+\b",
             "step or phase comment left from how the code was built"),
        rule("scaffold-name", r"(?i)\b[A-Za-z_]*(?:checkpoint|step|part|phase)_?\d+\w*",
             "name refers to a build step or phase"),
        rule("coverage-ignore", r"pragma:\s*no\s*cover|\b(?:istanbul|c8|v8)\s+ignore\b|\bLCOV_EXCL",
             "coverage pragma: test the path or delete it"),
        rule("placeholder-string", r"(?i)[\"'](?:placeholder|not implemented|dummy|lorem ipsum|changeme)[\"']",
             "placeholder value"),
    )


def todo(lead, stands_in_for=None):
    return rule("todo", rf"(?:{lead})[^\n]*{MARKERS}", "TODO or FIXME left in the change",
                stands_in_for=stands_in_for)


HASH, SLASH, SQL = r"#", r"//|/\*|^\s*\*", r"--|/\*"

PYTHON = Language("python", "python.md", by_ext(".py"), (
    Linter(ruff, (
        "E722", "BLE001", "S110", "S112", "TRY002", "TRY004", "TRY201", "TRY203", "TRY300", "TRY400",
        "TRY401", "B904", "UP", "SIM102", "SIM108", "SIM110", "SIM118", "RET501", "RET503", "RET504",
        "RET505", "PLR1711", "PLW0120", "PIE790", "PIE807", "PIE810", "PERF102", "PERF401", "PERF402",
        "PERF403", "ERA001", "FIX001", "FIX002", "FIX003", "FIX004", "FBT001", "FBT002")),
), (
    *shared(HASH),
    rule("py/not-implemented", r"\braise\s+NotImplementedError\b", "placeholder unless an abstract method"),
    rule("py/none-tuple", r"\breturn\s+None\s*,", "error returned as a tuple; raise instead"),
    rule("py/except-bug-types",
         r"\bexcept\s*\((?=[^)]*,)(?=[^)]*\b(?:KeyError|TypeError|AttributeError|NameError|IndexError)\b)",
         "programming errors caught beside other errors"),
    rule("py/placeholder-body", r"^\s*def\s[^\n]*:\s*\n\s*(?:pass|\.\.\.)\s*$", "function body is only a placeholder"),
    todo(HASH, "ruff"),
    rule("py/bare-except", r"^\s*except\s*:", "bare except (E722)", stands_in_for="ruff"),
    rule("py/swallow", r"^\s*except[^\n]*:\s*\n\s*(?:pass|continue|\.\.\.)\s*$",
         "handler swallows the error (S110, S112)", stands_in_for="ruff"),
    rule("py/broad-except", r"^\s*except\s*\(?\s*(?:Base)?Exception\b", "blind except (BLE001)", stands_in_for="ruff"),
    rule("py/old-typing", r"\b(?:typing\.)?(?:List|Dict|Optional|Union)\[", "pre-3.9 typing (UP006, UP007, UP045)",
         stands_in_for="ruff"),
    rule("py/object-base", r"^\s*class\s+\w+\s*\(\s*object\s*\)", "useless object base (UP004)", stands_in_for="ruff"),
    rule("py/percent-format", r"['\"]\s*%\s+[\w(\[{]", "printf-style formatting (UP031)", stands_in_for="ruff"),
))

GO = Language("go", "go.md", by_ext(".go"), (
    Linter(golangci, (
        "errcheck", "errorlint", "nilerr", "nilnil", "wrapcheck", "godox", "unparam", "unused", "ineffassign",
        "copyloopvar", "intrange", "usestdlibvars", "exptostd", "forcetypeassert", "iface", "revive",
        "gocritic", "modernize")),
), (
    *shared(SLASH),
    rule("go/placeholder-panic", r"(?i)panic\(\"(?:not implemented|unimplemented|todo)", "placeholder panic"),
    rule("go/ioutil", r"\"io/ioutil\"", "deprecated io/ioutil"),
    rule("go/log-and-continue", r"log\.\w+\([^\n]*\berr\b[^\n]*\)\s*\n\s*(?:continue|return nil)\b",
         "error logged and dropped"),
    todo(SLASH, "golangci-lint"),
    rule("go/blank-error", r",\s*_\s*:?=\s*[\w.]+\(|^\s*_\s*=\s*[\w.]+\(", "result discarded with _ (errcheck)",
         stands_in_for="golangci-lint"),
    rule("go/interface-empty", r"\binterface\{\}", "interface{} instead of any (use-any)",
         stands_in_for="golangci-lint"),
    rule("go/errorf-v", r"fmt\.Errorf\([^)]*%v[^)]*\berr\b", "error wrapped with %v, not %w (errorlint)",
         stands_in_for="golangci-lint"),
))

RUST = Language("rust", "rust.md", by_ext(".rs"), (
    Linter(clippy, (
        "unwrap_used", "expect_used", "unwrap_in_result", "panic_in_result_fn", "map_err_ignore",
        "let_underscore_must_use", "let_underscore_future", "unused_result_ok", "match_wild_err_arm", "todo",
        "unimplemented", "dbg_macro", "unnecessary_wraps", "unused_self", "single_call_fn", "manual_let_else",
        "legacy_numeric_constants", "manual_find", "manual_flatten", "manual_strip", "manual_ok_or",
        "manual_unwrap_or_default", "manual_clamp", "manual_div_ceil", "manual_abs_diff", "manual_split_once",
        "manual_retain", "needless_range_loop")),
), (
    *shared(SLASH),
    todo(SLASH),
    rule("rust/unit-error", r"Result<[^,>]+,\s*\(\)\s*>", "() as an error type (C-GOOD-ERR)"),
    rule("rust/try-macro", r"\btry!\(", "try! macro; use ?"),
    rule("rust/unwrap", r"\.(?:unwrap|expect)\(", "unwrap or expect (unwrap_used, expect_used)",
         stands_in_for="clippy"),
    rule("rust/placeholder", r"\b(?:todo|unimplemented)!\(", "placeholder macro (todo, unimplemented)",
         stands_in_for="clippy"),
    rule("rust/dbg", r"\bdbg!\(", "leftover dbg! (dbg_macro)", stands_in_for="clippy"),
    rule("rust/map-err-ignore", r"\.map_err\(\s*\|_\|", "source error discarded (map_err_ignore)",
         stands_in_for="clippy"),
    rule("rust/legacy-const", r"std::[ui](?:8|16|32|64|128|size)::(?:MAX|MIN)\b|::(?:max|min)_value\(\)",
         "legacy numeric constant (legacy_numeric_constants)", stands_in_for="clippy"),
))

ESLINT_CORE = {
    "no-empty": "error",
    "no-useless-catch": "error",
    "preserve-caught-error": "error",
    "prefer-const": "error",
    "no-var": "error",
    "no-useless-return": "error",
    "no-useless-constructor": "error",
    "prefer-object-has-own": "error",
    "no-useless-assignment": "error",
    "no-warning-comments": "[error, {terms: [todo, fixme, xxx, hack], location: anywhere}]",
}
# Reported only when the repo's own eslint config turns them on; they need its parser and tsconfig.
ESLINT_REPO = tuple(f"@typescript-eslint/{r}" for r in (
    "only-throw-error", "no-floating-promises", "no-misused-promises", "use-unknown-in-catch-callback-variable",
    "no-unnecessary-condition", "no-unnecessary-type-assertion", "no-explicit-any", "ban-ts-comment",
    "no-extraneous-class", "no-useless-constructor", "no-empty-function", "prefer-nullish-coalescing",
    "prefer-optional-chain", "prefer-includes", "prefer-for-of", "no-namespace", "no-require-imports",
    "return-await"))

TYPESCRIPT = Language("typescript", "typescript.md",
                      by_ext(".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".astro"), (
    Linter(eslint, (ESLINT_CORE, ESLINT_REPO)),
), (
    *shared(SLASH),
    rule("ts/placeholder", r"(?i)throw new Error\(\s*['\"`](?:not implemented|todo|unimplemented)",
         "placeholder throw"),
    rule("ts/catch-noop", r"\.catch\(\s*\(\s*\w*\s*\)\s*=>\s*(?:\{\s*\}|undefined|null)\s*\)",
         "promise rejection swallowed"),
    todo(SLASH, "eslint"),
    rule("ts/empty-catch", r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}", "empty catch (no-empty)", stands_in_for="eslint"),
    rule("ts/ts-ignore", r"@ts-(?:ignore|nocheck)\b", "type check suppressed (ban-ts-comment)", stands_in_for="eslint"),
    rule("ts/any", r":\s*any\b|\bas\s+any\b|<any>", "any escape (no-explicit-any)", stands_in_for="eslint"),
    rule("ts/var", r"(?:^|[;{(]\s*)var\s+[\w$\[{]", "var declaration (no-var)", stands_in_for="eslint"),
))

SWIFT = Language("swift", "swift.md", by_ext(".swift"), (
    Linter(swiftlint, (
        "force_try", "force_cast", "force_unwrapping", "unhandled_throwing_task",
        "discarded_notification_center_observer", "no_empty_block", "todo", "fatal_error_message",
        "unavailable_function", "empty_xctest_method", "legacy_constructor", "legacy_random", "legacy_hashing",
        "legacy_multiple", "legacy_cggeometry_functions", "first_where", "last_where", "contains_over_filter_count",
        "contains_over_first_not_nil", "sorted_first_last", "empty_count", "toggle_bool",
        "unneeded_synthesized_initializer", "unused_optional_binding")),
), (
    *shared(SLASH),
    rule("swift/try-optional-discard", r"^\s*(?:_\s*=\s*)?try\?\s", "failure discarded with try?"),
    rule("swift/catch-print", r"catch\s*\{\s*print\(", "error printed and dropped"),
    rule("swift/debug-print", r"^\s*(?:print|debugPrint|dump)\(", "leftover debug print"),
    todo(SLASH, "swiftlint"),
    rule("swift/force-try", r"\btry!", "try! (force_try)", stands_in_for="swiftlint"),
    rule("swift/force-cast", r"\bas!\s", "as! (force_cast)", stands_in_for="swiftlint"),
    rule("swift/empty-catch", r"catch\s*(?:let\s+\w+\s*)?\{\s*\}", "empty catch (no_empty_block)",
         stands_in_for="swiftlint"),
    rule("swift/placeholder-fatal", r"fatalError\(\s*(?:\"(?:not implemented|unimplemented|todo)[^\"]*\")?\s*\)",
         "placeholder fatalError (fatal_error_message)", stands_in_for="swiftlint"),
    rule("swift/legacy-random", r"\barc4random(?:_uniform)?\(", "arc4random (legacy_random)",
         stands_in_for="swiftlint"),
))

SQL_LANG = Language("sql", "sql.md", by_ext(".sql"), (
    Linter(sqlfluff, ("AM01", "AM04", "AM06", "AM07", "AM08", "AM09", "ST01", "ST02", "ST03", "ST04", "ST10",
                      "ST11", "AL05", "AL09", "CV02", "CV05", "CV12", "RF01")),
), (
    *shared(SQL),
    todo(SQL),
    rule("sql/when-others", r"(?i)when\s+others\s+then\s+(?:null|raise\s+notice)", "every error swallowed"),
    rule("sql/do-nothing", r"(?i)on\s+conflict(?:\s*\([^)]*\))?\s+do\s+nothing",
         "conflict silently skipped; confirm it is expected"),
    rule("sql/select-star", r"(?i)select\s+\*", "SELECT * (AM04)", stands_in_for="sqlfluff"),
    rule("sql/eq-null", r"(?i)(?:=|<>|!=)\s*null\b", "comparison with NULL is never true (CV05)",
         stands_in_for="sqlfluff"),
    rule("sql/where-true", r"(?i)where\s+1\s*=\s*1\b", "constant condition (ST10)", stands_in_for="sqlfluff"),
))

TERRAFORM = Language("terraform", "terraform.md", by_ext(".tf"), (
    Linter(tflint, (
        "terraform_deprecated_interpolation", "terraform_deprecated_index", "terraform_deprecated_lookup",
        "terraform_empty_list_equality", "terraform_unused_declarations", "terraform_unused_required_providers",
        "terraform_map_duplicate_keys", "terraform_module_pinned_source", "terraform_module_version",
        "terraform_required_providers", "terraform_required_version", "terraform_typed_variables",
        "terraform_documented_variables", "terraform_documented_outputs", "terraform_comment_syntax")),
), (
    *shared(r"#|//"),
    rule("tf/placeholder", rf"(?i){MARKERS}|\bCHANGEME\b|\bREPLACE_?ME\b|\"(?:example|xxx+)\"", "placeholder value"),
    rule("tf/sensitive-var-unflagged",
         r"variable\s+\"[^\"]*(?:password|secret|token|private_key|api_key)[^\"]*\"\s*\{(?:(?!sensitive\s*=\s*true)[^}])*\}",
         "secret-looking variable without sensitive = true"),
    rule("tf/local-exec", r"provisioner\s+\"local-exec\"|data\s+\"external\"", "shell-out where a provider may do it"),
    rule("tf/public-member", r"\"(?:allUsers|allAuthenticatedUsers)\"", "public IAM member"),
    rule("tf/open-cidr", r"\"0\.0\.0\.0/0\"|\"::/0\"", "open CIDR; check the direction"),
    rule("tf/broad-role", r"\"roles/(?:owner|editor)\"", "primitive role"),
    rule("tf/interp-only", r"=\s*\"\$\{[^}\"]+\}\"\s*$",
         "0.11-style interpolation (terraform_deprecated_interpolation)", stands_in_for="tflint"),
    rule("tf/slash-comment", r"^\s*//", "// comment; use # (terraform_comment_syntax)", stands_in_for="tflint"),
    rule("tf/empty-list-eq", r"[!=]=\s*\[\s*\]", "== [] emptiness test (terraform_empty_list_equality)",
         stands_in_for="tflint"),
    rule("tf/untyped-var", r"variable\s+\"[^\"]+\"\s*\{(?:(?!\btype\s*=)[^}])*\}",
         "variable without type (terraform_typed_variables)", stands_in_for="tflint"),
    rule("tf/unpinned-git-module", r"source\s*=\s*\"git(?:::|@)(?![^\"]*\?ref=)[^\"]*\"",
         "git module without ?ref= (terraform_module_pinned_source)", stands_in_for="tflint"),
))

SHELLCHECK_CODES = ("SC2155", "SC2164", "SC2181", "SC2015", "SC2086", "SC2046", "SC2068", "SC2006", "SC2034",
                    "SC2154", "SC2312", "SC2310", "SC2311", "SC2317", "SC2269", "SC2230", "SC2115", "SC2251",
                    "SC2320", "SC2294", "SC2045", "SC2116")
SHEBANG = re.compile(r"^#!.*\b(?:ba|da|k|z)?sh\b")

SHELL = Language("shell", "shell.md",
                 lambda path, first: PurePosixPath(path).suffix in (".sh", ".bash")
                 or (not PurePosixPath(path).suffix and bool(SHEBANG.match(first))), (
    Linter(shellcheck, SHELLCHECK_CODES),
), (
    *shared(r"#|echo\s+[\"']?(?:=+\s*)?"),
    rule("sh/no-errexit", r"^\s*set\s+-[a-z]*e|set\s+-o\s+errexit", "new script without set -e", missing=True),
    rule("sh/errexit-off", r"^\s*set\s+\+e\b", "strict mode turned off"),
    rule("sh/swallow", r"\|\|\s*(?:true|:)\s*(?:$|;|#)", "failure swallowed with || true"),
    rule("sh/curl-nofail", r"\bcurl\b(?![^\n]*(?:\s-[a-zA-Z]*f|--fail))", "curl without --fail passes HTTP errors on"),
    rule("sh/pipe-to-shell", r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b",
         "remote script piped to a shell"),
    rule("sh/chmod-777", r"\bchmod\s+(?:-R\s+)?0?777\b", "world-writable mode"),
    rule("sh/secret-echo", r"(?i)echo\s+[^\n]*\$\{?\w*(?:TOKEN|SECRET|PASSWORD|API_KEY)\w*", "secret printed to logs"),
    rule("sh/placeholder", rf"(?i){MARKERS}|\bnot\s+implemented\b", "placeholder left in the change"),
    rule("sh/eval", r"^\s*eval\s", "eval (SC2294)", stands_in_for="shellcheck"),
    rule("sh/backticks", r"`[^`\n]+`", "backticks instead of $(...) (SC2006)", stands_in_for="shellcheck"),
    rule("sh/which", r"(?:^|[;&|(]|\b(?:if|then|do)\b)\s*which\s",
         "which instead of command -v (SC2230)", stands_in_for="shellcheck"),
    rule("sh/cd-unchecked", r"^\s*cd\s+[^|&;\n]+$", "cd without || exit (SC2164)", stands_in_for="shellcheck"),
))

ACTIONLINT_KINDS = frozenset({"expression", "action", "deprecated-commands", "if-cond", "permissions", "credentials",
                              "shellcheck", "syntax-check"})
ZIZMOR_AUDITS = ("template-injection", "excessive-permissions", "unpinned-uses", "artipacked", "dangerous-triggers",
                 "github-env", "secrets-inherit", "overprovisioned-secrets", "secrets-outside-env", "cache-poisoning",
                 "unsound-condition", "superfluous-actions", "unpinned-images", "use-trusted-publishing")
UNTRUSTED = (r"github\.(?:event\.(?:issue|pull_request|comment|review|review_comment|head_commit|commits|pages)"
             r"|head_ref)")

ACTIONS = Language("github-actions", "github-actions.md",
                   lambda path, _first: bool(re.fullmatch(r"(?:.*/)?\.github/workflows/[^/]+\.ya?ml", path)), (
    Linter(actionlint, (ACTIONLINT_KINDS, frozenset(SHELLCHECK_CODES))),
    Linter(zizmor, ZIZMOR_AUDITS),
), (
    *shared(HASH),
    rule("gha/no-permissions", r"^permissions:", "new workflow without a top-level permissions block", missing=True),
    rule("gha/write-all", r"^\s*permissions:\s*write-all\b", "write-all token"),
    rule("gha/continue-on-error", r"^\s*continue-on-error:\s*true\b", "job or step failure ignored"),
    rule("gha/run-swallow", r"\|\|\s*(?:true|:)\b", "failure swallowed with || true"),
    rule("gha/placeholder", rf"(?i){MARKERS}|\bchangeme\b", "placeholder left in the change"),
    rule("gha/step-name", r"(?i)name:\s*[\"']?(?:step|phase)\s*\d+", "step named after a build phase"),
    rule("gha/untrusted-expr-in-run", rf"^\s*-?\s*run:[^\n]*\$\{{\{{\s*{UNTRUSTED}",
         "untrusted input in run: (actionlint expression)", stands_in_for="actionlint"),
    rule("gha/if-constant", r"^\s*if:\s*(?:false|true)\s*$", "constant if: (actionlint if-cond)",
         stands_in_for="actionlint"),
    rule("gha/set-output", r"::(?:set-output|save-state|set-env|add-path)\b",
         "deprecated workflow command (actionlint deprecated-commands)", stands_in_for="actionlint"),
    rule("gha/old-action", r"actions/(?:checkout|setup-node|cache|upload-artifact|download-artifact)@v[1-3]\b",
         "outdated action (actionlint action)", stands_in_for="actionlint"),
    rule("gha/unpinned-uses", r"^\s*-?\s*uses:\s*(?!\./|docker://)[^@\s]+@(?![0-9a-f]{40}\b)\S+",
         "action not pinned to a commit SHA (zizmor unpinned-uses)", stands_in_for="zizmor"),
    rule("gha/pr-target", r"^\s*pull_request_target\s*:?", "dangerous trigger (zizmor dangerous-triggers)",
         stands_in_for="zizmor"),
    rule("gha/secrets-inherit", r"^\s*secrets:\s*inherit\b", "all secrets passed on (zizmor secrets-inherit)",
         stands_in_for="zizmor"),
    rule("gha/tojson-secrets", r"toJSON\(\s*secrets\s*\)", "whole secrets context exposed (zizmor)",
         stands_in_for="zizmor"),
))

LANGUAGES = (ACTIONS, PYTHON, GO, RUST, TYPESCRIPT, SWIFT, SQL_LANG, TERRAFORM, SHELL)


def language_of(path, first_line):
    return next((lang for lang in LANGUAGES if lang.matches(path, first_line)), None)
