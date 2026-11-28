import json
from collections import defaultdict
from pathlib import Path

from .tools import Finding, NotPerformedError, Outcome, nearest_parent_with, require, resolve, run_tool

NAME = "clippy"


def primary_span(message):
    return next((s for s in message.get("spans", []) if s.get("is_primary")), None)


def parse(text, base):
    """Clippy hits plus the files of any compile error, from cargo's JSON lines."""
    findings, errors = [], []
    for raw in text.splitlines():
        if not raw.startswith("{"):
            continue
        msg = json.loads(raw)
        if msg.get("reason") != "compiler-message":
            continue
        diag = msg["message"]
        span = primary_span(diag)
        code = (diag.get("code") or {}).get("code") or ""
        if diag.get("level") == "error":
            errors.append(diag.get("message", "build error"))
        elif code.startswith("clippy::") and span:
            findings.append(Finding(resolve(span["file_name"], base), span["line_start"], NAME,
                                    code.removeprefix("clippy::"), diag["message"]))
    return findings, errors


def run(files, root, rules):
    require("cargo")
    crates = defaultdict(list)
    for f in files:
        crate = nearest_parent_with(f, root, "Cargo.toml")
        if crate is None:
            raise NotPerformedError(f"no Cargo.toml above {Path(f).relative_to(root)}")
        crates[crate].append(f)

    lints = ["-A", "clippy::all"]
    for rule in rules:
        lints += ["-W", f"clippy::{rule}"]
    findings, skipped = [], {}
    for crate, crate_files in sorted(crates.items()):
        cmd = ["cargo", "--offline", "clippy", "--message-format=json", "--all-targets", "--no-deps",
               "--manifest-path", str(crate / "Cargo.toml"), "--", *lints]
        r = run_tool(cmd, cwd=crate, ok_codes=(0, 101))
        # Span paths are relative to the workspace root, which can sit above the crate.
        manifest = run_tool(["cargo", "--offline", "locate-project", "--workspace", "--message-format", "plain"],
                            cwd=crate).stdout.strip()
        crate_findings, errors = parse(r.stdout, Path(manifest).parent)
        if r.returncode != 0 or errors:
            reason = f"does not build: {errors[0] if errors else 'cargo exit ' + str(r.returncode)}"
            skipped |= dict.fromkeys(map(str, crate_files), reason)
        findings += crate_findings
    return Outcome(findings, skipped)
