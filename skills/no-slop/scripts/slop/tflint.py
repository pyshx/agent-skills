import json
from collections import defaultdict
from pathlib import Path

from .tools import Finding, NotPerformedError, Outcome, require, resolve, run_tool

NAME = "tflint"


def parse(text, base):
    data = json.loads(text or "{}")
    if errors := data.get("errors"):
        raise NotPerformedError(f"{errors[0].get('message', 'error')}")
    return Outcome([
        Finding(resolve(i["range"]["filename"], base), i["range"]["start"]["line"], NAME,
                i["rule"]["name"], i["message"])
        for i in data.get("issues") or []
    ], {})


def run(files, root, rules):
    """One run per module directory; never `--init`, which downloads plugins."""
    exe = require(NAME)
    modules = defaultdict(list)
    for f in files:
        modules[Path(f).parent].append(Path(f).name)
    findings = []
    for mod, names in sorted(modules.items()):
        cmd = [exe, f"--chdir={mod}", "--format=json", "--call-module-type=none", "--force"]
        cmd += [f"--only={r}" for r in rules] + [f"--filter={n}" for n in names]
        findings += parse(run_tool(cmd, cwd=root).stdout, mod).findings
    return Outcome(findings, {})
