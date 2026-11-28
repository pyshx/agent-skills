import json
import re
from pathlib import Path

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "sqlfluff"
CONFIG_FILES = (".sqlfluff", "setup.cfg", "tox.ini", "pyproject.toml")


def configured(root):
    """True when a repo config names the dialect, so the repo's templater and dialect apply."""
    for name in CONFIG_FILES:
        p = Path(root) / name
        if p.is_file() and re.search(r"^\s*dialect\s*=", p.read_text(encoding="utf-8"), re.MULTILINE):
            return True
    return False


def parse(text, base):
    findings, skipped = [], {}
    for result in json.loads(text or "[]"):
        path = resolve(result["filepath"], base)
        for v in result.get("violations", []):
            line = v.get("start_line_no") or v.get("line_no") or 1
            if v["code"] in ("PRS", "TMP"):
                skipped[path] = f"cannot parse: {v['description']}"
            else:
                findings.append(Finding(path, line, NAME, v["code"], v["description"]))
    return Outcome(findings, skipped)


def run(files, root, rules):
    exe = require(NAME)
    cmd = [exe, "lint", "--rules", ",".join(rules), "--format", "json",
           "--disable-progress-bar", "--processes", "1"]
    notes = ()
    if not configured(root):
        cmd += ["--dialect", "ansi", "--templater", "raw"]
        notes = ("no sqlfluff dialect configured in the repo; linted as ansi",)
    # Exit 1 covers both rule hits and unparsable files; parse() tells them apart.
    r = run_tool([*cmd, "--", *map(str, files)], cwd=root, ok_codes=(0, 1))
    return parse(r.stdout, root)._replace(notes=notes)
