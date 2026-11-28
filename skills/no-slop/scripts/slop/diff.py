"""The lines a unified diff adds, per file."""

import re
from typing import NamedTuple

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


class FileChange(NamedTuple):
    added: dict  # line number -> text
    new: bool  # the diff creates the file, so `added` is the whole file


def parse_diff(diff):
    changes, path, lineno, new = {}, None, 0, False
    for raw in diff.splitlines():
        if raw.startswith("--- "):
            new = raw[4:].split("\t")[0] == "/dev/null"
        elif raw.startswith("+++ "):
            target = raw[4:].split("\t")[0]
            path = None if target == "/dev/null" else target.removeprefix("b/")
            if path is not None:
                changes.setdefault(path, FileChange({}, new))
        elif raw.startswith("\\"):
            continue
        elif m := HUNK.match(raw):
            lineno = int(m.group(1))
        elif path is None:
            continue
        elif raw.startswith("+"):
            changes[path].added[lineno] = raw[1:]
            lineno += 1
        elif raw.startswith(" "):
            lineno += 1
    return {p: c for p, c in changes.items() if c.added}


def runs(added):
    """Consecutive added lines joined, as (first line number, text), so a rule can span lines."""
    start, block, prev = None, [], None
    for n in sorted(added):
        if prev is not None and n != prev + 1:
            yield start, "\n".join(block)
            start, block = None, []
        if start is None:
            start = n
        block.append(added[n])
        prev = n
    if block:
        yield start, "\n".join(block)
