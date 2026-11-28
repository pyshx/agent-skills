import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path

from .tools import Finding, NotPerformedError, Outcome, nearest_parent_with, require, resolve, run_tool

NAME = "golangci-lint"
SUBRULE_LINTERS = {"revive", "gocritic"}

# errcheck check-blank, godox keywords, and the revive rule list are config-only.
# gocritic's unlambda, singleCaseSwitch, elseif, and sloppyTypeAssert are on by default.
CONFIG = """version: "2"
linters:
  settings:
    errcheck: { check-blank: true, check-type-assertions: true }
    errorlint: { errorf: true, asserts: true, comparison: true }
    godox: { keywords: [TODO, FIXME, BUG, HACK, XXX] }
    nilnil: { detect-opposite: true }
    gocritic: { enabled-checks: [unnecessaryDefer, unnecessaryBlock] }
    revive:
      rules:
        - name: empty-block
        - name: unhandled-error
        - name: deep-exit
        - name: use-any
        - name: unnecessary-format
        - name: use-errors-new
        - name: redundant-test-main-exit
        - name: identical-branches
        - name: unused-receiver
        - name: superfluous-else
        - name: indent-error-flow
        - name: use-fmt-print
"""


def known_linters(exe):
    out = run_tool([exe, "help", "linters"], cwd=None).stdout
    return set(re.findall(r"^(\S+?):", out, re.MULTILINE))


def rule_of(issue):
    linter = issue["FromLinter"]
    if linter in SUBRULE_LINTERS and (m := re.match(r"([\w-]+):", issue["Text"])):
        return f"{linter}:{m.group(1)}"
    return linter


def parse(text, base):
    findings, skipped = [], {}
    for issue in (json.loads(text or "{}").get("Issues") or []):
        path = resolve(issue["Pos"]["Filename"], base)
        if issue["FromLinter"] == "typecheck":
            skipped[path] = f"does not build: {issue['Text']}"
        else:
            findings.append(Finding(path, issue["Pos"]["Line"], NAME, rule_of(issue), issue["Text"]))
    return Outcome(findings, skipped)


def run(files, root, rules):
    exe = require(NAME)
    available = known_linters(exe)
    enabled = [r for r in rules if r in available]
    modules = defaultdict(set)
    for f in files:
        mod = nearest_parent_with(f, root, "go.mod")
        if mod is None:
            raise NotPerformedError(f"no go.mod above {Path(f).relative_to(root)}")
        modules[mod].add(Path(f).parent)

    findings, skipped = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "golangci.yml"
        config.write_text(CONFIG, encoding="utf-8")
        for mod, dirs in sorted(modules.items()):
            pkgs = sorted(f"./{d.relative_to(mod).as_posix()}" for d in dirs)
            cmd = [exe, "run", "-c", str(config), "--default=none", "--enable-only=" + ",".join(enabled),
                   "--output.json.path=stdout", "--show-stats=false", "--issues-exit-code=0",
                   "--path-mode=abs", "--max-issues-per-linter=0", "--max-same-issues=0", *pkgs]
            out = parse(run_tool(cmd, cwd=mod).stdout, mod)
            findings += out.findings
            skipped |= out.skipped
    notes = tuple(f"linter {r} unknown to this {NAME}, skipped" for r in rules if r not in available)
    return Outcome(findings, skipped, notes)
