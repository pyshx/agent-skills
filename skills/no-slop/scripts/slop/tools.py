"""What every linter adapter shares: the finding shape and the subprocess call."""

import os
import shutil
import subprocess
from pathlib import Path
from typing import NamedTuple

TIMEOUT_SECONDS = 900

# Tokens that would let a linter reach a network API are dropped from its environment.
NETWORK_TOKENS = ("GH_TOKEN", "GITHUB_TOKEN", "ZIZMOR_GITHUB_TOKEN")
OFFLINE_ENV = {"GOPROXY": "off", "GOTOOLCHAIN": "local", "GOFLAGS": "-mod=readonly"}


class Finding(NamedTuple):
    path: str
    line: int
    source: str
    rule: str
    message: str


class Outcome(NamedTuple):
    findings: list
    skipped: dict  # path -> reason, for files the tool could not check
    notes: tuple = ()


class NotPerformedError(Exception):
    """The tool did not check anything; the message is the reason."""


def require(tool):
    exe = shutil.which(tool)
    if not exe:
        raise NotPerformedError("not installed")
    return exe


def run_tool(cmd, cwd, ok_codes=(0,)):
    env = {k: v for k, v in os.environ.items() if k not in NETWORK_TOKENS}
    env.update(OFFLINE_ENV)
    try:
        r = subprocess.run(
            cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=TIMEOUT_SECONDS, check=False,
        )
    except subprocess.TimeoutExpired as e:
        raise NotPerformedError(f"timed out after {TIMEOUT_SECONDS}s") from e
    if r.returncode not in ok_codes:
        raise NotPerformedError(f"exit {r.returncode}: {first_line(r.stderr or r.stdout)}")
    return r


def first_line(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines[0][:200] if lines else "no output"


def resolve(name, base):
    p = Path(name)
    return str(p if p.is_absolute() else Path(base) / p)


def nearest_parent_with(path, root, marker):
    """Closest directory from `path` up to `root` that holds `marker`, or None."""
    d = Path(path).parent
    root = Path(root)
    while True:
        if (d / marker).is_file():
            return d
        if d == root or d == d.parent:
            return None
        d = d.parent
