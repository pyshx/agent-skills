import json

from .tools import Finding, Outcome, require, resolve, run_tool

NAME = "swiftlint"


def parse(text, base):
    return Outcome([
        Finding(resolve(v["file"], base), v["line"], NAME, v["rule_id"], v["reason"])
        for v in json.loads(text or "[]")
    ], {})


def run(files, root, rules):
    exe = require(NAME)
    cmd = [exe, "lint", "--reporter", "json", "--quiet"]
    cmd += [arg for r in rules for arg in ("--only-rule", r)]
    # Exit 2 means an error-severity violation, which the JSON still lists.
    r = run_tool([*cmd, "--", *map(str, files)], cwd=root, ok_codes=(0, 2))
    return parse(r.stdout, root)
