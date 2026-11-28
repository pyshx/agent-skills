"""Line patterns for what no linter covers, and stand-ins for a linter that did not run."""

import re
from typing import NamedTuple

from .diff import runs
from .tools import Finding

SOURCE = "regex"


class Rule(NamedTuple):
    id: str
    pattern: re.Pattern
    message: str
    stands_in_for: str | None  # tool name: run only on files that tool did not check
    missing: bool  # hit on a new file that lacks the pattern, instead of on a match


def rule(rule_id, pattern, message, *, stands_in_for=None, missing=False):
    return Rule(rule_id, re.compile(pattern, re.MULTILINE), message, stands_in_for, missing)


def first_char_line(text, start, offset):
    """Line number of the match's first non-blank character; patterns may open with `\\s*`."""
    rest = text[offset:]
    pos = offset + len(rest) - len(rest.lstrip())
    return start + text.count("\n", 0, pos)


def scan(path, change, rules):
    hits = set()
    for r in rules:
        if r.missing:
            whole = "\n".join(change.added[n] for n in sorted(change.added))
            if change.new and not r.pattern.search(whole):
                hits.add((1, r))
            continue
        for start, text in runs(change.added):
            for m in r.pattern.finditer(text):
                hits.add((first_char_line(text, start, m.start()), r))
    return [Finding(path, line, SOURCE, r.id, r.message) for line, r in hits]
