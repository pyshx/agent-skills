#!/usr/bin/env python3
"""Flag slop in the lines a branch adds: linters first, regex for what they miss.

Usage: slop_scan.py [--base <ref>] [--diff-file <path>] [--no-linters]

Prints `path:line source:rule  message` per hit on stdout and one
`not performed: <tool>: <reason>` line on stderr per linter or file that was not checked.
Exit 1 on hits, else 2 when any check was not performed, else 0.
"""

import argparse
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from slop import regex
from slop.diff import parse_diff
from slop.languages import LANGUAGES, language_of
from slop.tools import NotPerformedError


def git(*args, cwd=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd, check=False)


def merge_base(base):
    candidates = [base] if base else ["origin/HEAD", "main"]
    for ref in candidates:
        r = git("merge-base", ref, "HEAD")
        if r.returncode == 0:
            return r.stdout.strip()
    sys.exit(f"slop_scan: no merge base with {' or '.join(candidates)}")


def first_line(root, path, change):
    p = root / path
    if p.is_file():
        with p.open(encoding="utf-8", errors="replace") as f:
            return f.readline().rstrip("\n")
    return change.added.get(1, "")


def relative(path, root):
    try:
        return Path(path).resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def run_linter(linter, paths, root):
    """Hits with repo-relative paths, {path: reason} for files the linter did not check, and its notes."""
    on_disk = [p for p in paths if (root / p).is_file()]
    skipped = dict.fromkeys((p for p in paths if p not in on_disk), "file not on disk")
    if not on_disk:
        return [], skipped, ()
    try:
        out = linter.tool.run([root / p for p in on_disk], root, linter.rules)
    except NotPerformedError as e:
        return [], dict.fromkeys(paths, str(e)), ()
    for path, reason in out.skipped.items():
        if rel := relative(path, root):
            skipped[rel] = reason
    hits = [f._replace(path=rel) for f in out.findings if (rel := relative(f.path, root))]
    return hits, skipped, out.notes


def scan(changes, root, *, use_linters):
    hits, not_performed, notes = [], [], []
    by_language = defaultdict(list)
    for path, change in changes.items():
        if lang := language_of(path, first_line(root, path, change)):
            by_language[lang.name].append(path)

    for lang in LANGUAGES:
        paths = by_language.get(lang.name, [])
        if not paths:
            continue
        unchecked = {}
        for linter in lang.linters:
            name = linter.tool.NAME
            if use_linters:
                found, skipped, tool_notes = run_linter(linter, paths, root)
            else:
                found, skipped, tool_notes = [], dict.fromkeys(paths, "--no-linters"), ()
            hits += [f for f in found if f.path in changes and f.line in changes[f.path].added]
            unchecked[name] = skipped
            notes += [f"{name}: {n}" for n in tool_notes]
            reasons = set(skipped.values())
            if len(skipped) == len(paths) and len(reasons) == 1:
                not_performed.append(f"{name}: {reasons.pop()}")
            else:
                not_performed += [f"{name}: {p}: {why}" for p, why in sorted(skipped.items())]
        for path in paths:
            rules = [r for r in lang.rules if r.stands_in_for is None or path in unchecked.get(r.stands_in_for, {})]
            hits += regex.scan(path, changes[path], rules)
    return sorted(set(hits), key=lambda f: (f.path, f.line, f.source, f.rule)), not_performed, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", help="base ref (default: origin/HEAD, then main)")
    ap.add_argument("--diff-file", help="scan this unified diff instead of git; paths resolve from the cwd")
    ap.add_argument("--no-linters", action="store_true", help="regex rules only")
    args = ap.parse_args()

    if args.diff_file:
        root = Path.cwd()
        diff = Path(args.diff_file).read_text(encoding="utf-8")
    else:
        root = Path(git("rev-parse", "--show-toplevel").stdout.strip() or ".")
        r = git("diff", "-U0", "--no-color", "--no-ext-diff", merge_base(args.base), cwd=root)
        if r.returncode != 0:
            sys.exit(f"slop_scan: git diff failed: {r.stderr.strip()}")
        diff = r.stdout

    hits, not_performed, notes = scan(parse_diff(diff), root, use_linters=not args.no_linters)
    for f in hits:
        print(f"{f.path}:{f.line} {f.source}:{f.rule}  {f.message}")
    for line in notes:
        print(f"note: {line}", file=sys.stderr)
    for line in not_performed:
        print(f"not performed: {line}", file=sys.stderr)
    if hits:
        return 1
    return 2 if not_performed else 0


if __name__ == "__main__":
    sys.exit(main())
