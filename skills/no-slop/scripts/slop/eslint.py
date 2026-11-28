import json
import re
from pathlib import Path

from .tools import Finding, NotPerformedError, Outcome, require, run_tool

NAME = "eslint"
REPO_CONFIGS = ("eslint.config.js", "eslint.config.mjs", "eslint.config.cjs",
                "eslint.config.ts", "eslint.config.mts", "eslint.config.cts")
UNKNOWN_RULE = re.compile(r'Could not find "([^"]+)" in plugin "([^"]+)"')


def executable(root):
    local = Path(root) / "node_modules" / ".bin" / "eslint"
    return str(local) if local.is_file() else require(NAME)


def parse(text, rules):
    """Selected-rule hits, plus the files eslint ignored or could not parse."""
    findings, skipped = [], {}
    for result in json.loads(text or "[]"):
        path = result["filePath"]
        for m in result["messages"]:
            if m.get("fatal"):
                skipped[path] = f"parse error: {m['message']}"
            elif m.get("ruleId") is None:
                skipped[path] = m["message"]
            elif m["ruleId"] in rules:
                findings.append(Finding(path, m["line"], NAME, m["ruleId"], m["message"]))
    return Outcome(findings, skipped)


def run(files, root, rules):
    """Core rules from the CLI; the repo's own config, when it has one, adds parsers and typed rules."""
    exe = executable(root)
    core_rules, repo_rules = rules
    core = dict(core_rules)
    has_config = any((Path(root) / c).is_file() for c in REPO_CONFIGS)
    dropped = []
    while True:
        cmd = [exe, "-f", "json"] + ([] if has_config else ["--no-config-lookup"])
        for rule, setting in core.items():
            cmd += ["--rule", f"{rule}: {setting}"]
        r = run_tool([*cmd, "--", *map(str, files)], cwd=root, ok_codes=(0, 1, 2))
        if r.returncode != 2:
            break
        m = UNKNOWN_RULE.search(r.stderr + r.stdout)
        if not (m and m.group(1) in core):
            raise NotPerformedError(f"exit 2: {first_error(r)}")
        dropped.append(m.group(1))
        del core[m.group(1)]
    out = parse(r.stdout, {*core, *(repo_rules if has_config else ())})
    return out._replace(notes=tuple(f"rule {d} unknown to this {NAME}, skipped" for d in dropped))


def first_error(r):
    lines = [ln for ln in (r.stderr or r.stdout).splitlines() if ln.strip() and "Oops" not in ln]
    return lines[0][:200] if lines else "no output"
