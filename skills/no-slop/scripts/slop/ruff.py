import json
import re
from pathlib import Path

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "ruff"
SYNTAX_CODES = {None, "invalid-syntax", "E999"}


def target_version(root):
    pyproject = Path(root) / "pyproject.toml"
    if not pyproject.is_file():
        return None
    m = re.search(r"requires-python\s*=\s*[\"']\s*>=?\s*3\.(\d+)", pyproject.read_text(encoding="utf-8"))
    return f"py3{m.group(1)}" if m else None


def parse(text, base):
    findings, skipped = [], {}
    for d in json.loads(text or "[]"):
        path = resolve(d["filename"], base)
        if d.get("code") in SYNTAX_CODES:
            skipped[path] = f"syntax error: {d['message']}"
        else:
            findings.append(Finding(path, d["location"]["row"], NAME, d["code"], d["message"]))
    return Outcome(findings, skipped)


def run(files, root, rules):
    exe = require(NAME)
    cmd = [exe, "check", "--isolated", "--no-cache", "--no-fix", "--exit-zero",
           "--output-format", "json", "--select", ",".join(rules)]
    if version := target_version(root):
        cmd += ["--target-version", version]
    return parse(run_tool([*cmd, "--", *map(str, files)], cwd=root).stdout, root)
