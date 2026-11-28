import json
import re

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "actionlint"
SHELLCHECK_CODE = re.compile(r"\bSC(\d{4})\b")


def parse(text, base, kinds, shell_codes):
    """Keep the selected kinds; for `run:` scripts, only the selected ShellCheck codes."""
    findings = []
    for e in json.loads(text or "[]"):
        kind = e["kind"]
        if kind not in kinds:
            continue
        rule = kind
        if kind == "shellcheck":
            m = SHELLCHECK_CODE.search(e["message"])
            if not (m and f"SC{m.group(1)}" in shell_codes):
                continue
            rule = f"shellcheck:SC{m.group(1)}"
        findings.append(Finding(resolve(e["filepath"], base), e["line"], NAME, rule, e["message"]))
    return Outcome(findings, {})


def run(files, root, rules):
    exe = require(NAME)
    kinds, shell_codes = rules
    r = run_tool([exe, "-format", "{{json .}}", "--", *map(str, files)], cwd=root, ok_codes=(0, 1))
    return parse(r.stdout, root, kinds, shell_codes)
