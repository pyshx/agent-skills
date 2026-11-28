import json

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "zizmor"
# 0 clean, 11-14 findings by highest severity; 1-3 are errors.
OK_CODES = (0, 11, 12, 13, 14)


def location(finding):
    """Path and 1-based line of the finding's primary location (json-v1 rows are 0-based)."""
    locs = finding.get("locations") or [{}]
    loc = next((x for x in locs if x.get("symbolic", {}).get("kind") == "Primary"), locs[0])
    given = loc.get("symbolic", {}).get("key", {}).get("Local", {}).get("given_path", "")
    row = loc.get("concrete", {}).get("location", {}).get("start_point", {}).get("row", 0)
    return given, row + 1


def parse(text, base, audits):
    findings = []
    for f in json.loads(text or "[]"):
        if f["ident"] in audits:
            path, line = location(f)
            findings.append(Finding(resolve(path, base), line, NAME, f["ident"], f["desc"]))
    return Outcome(findings, {})


def run(files, root, rules):
    exe = require(NAME)
    cmd = [exe, "--offline", "--format", "json", "--persona", "regular",
           "--min-severity", "low", "--min-confidence", "medium", "--", *map(str, files)]
    return parse(run_tool(cmd, cwd=root, ok_codes=OK_CODES).stdout, root, set(rules))
