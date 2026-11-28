import json

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "shellcheck"
OPTIONAL_CHECKS = "check-extra-masked-returns,check-set-e-suppressed,deprecate-which"


def dialect(path):
    """`-s` for a file with no shebang, which shellcheck otherwise refuses (SC2148)."""
    with open(path, encoding="utf-8", errors="replace") as f:
        if f.readline().startswith("#!"):
            return []
    return ["-s", "bash" if str(path).endswith(".bash") else "sh"]


def parse(text, base, codes):
    # Filtering here, not with --include, because --include also hides SC1xxx parse errors.
    findings, skipped = [], {}
    for c in json.loads(text or "{}").get("comments", []):
        path = resolve(c["file"], base)
        if c["level"] == "error" and 1000 <= c["code"] < 2000:
            skipped[path] = f"parse error: SC{c['code']} {c['message']}"
        elif c["code"] in codes:
            findings.append(Finding(path, c["line"], NAME, f"SC{c['code']}", c["message"]))
    return Outcome(findings, skipped)


def run(files, root, rules):
    exe = require(NAME)
    codes = {int(r.removeprefix("SC")) for r in rules}
    findings, skipped = [], {}
    for f in files:
        cmd = [exe, "-f", "json1", "-S", "style", "-o", OPTIONAL_CHECKS, *dialect(f), "--", str(f)]
        out = parse(run_tool(cmd, cwd=root, ok_codes=(0, 1)).stdout, root, codes)
        findings += out.findings
        skipped |= out.skipped
    return Outcome(findings, skipped)
