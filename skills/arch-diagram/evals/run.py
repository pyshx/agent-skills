#!/usr/bin/env python3
"""Stopgap runner until `claude plugin eval` is available.

Reads cases in the official format (prompt.md / case.yaml / graders/*.md) as is, runs each
case with `claude -p` in a temporary work directory, and grades it with regex / file_exists.
tool_used and llm graders are not supported (skipped). Delete this file once the official
eval is in use.

usage:
  python3 run.py --dry-run                 # validate case definitions only (does not call claude)
  python3 run.py                           # run every case (uses many tokens)
  python3 run.py --case trap-no-template   # run one case
  python3 run.py --model claude-sonnet-5   # choose the model to run
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
SKILL_NAME = os.path.basename(SKILL_DIR)


def split_frontmatter(path):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'\A---\n(.*?)\n---\n?(.*)\Z', text, re.S)
    if not m:
        return {}, text
    return m.group(1), m.group(2).strip()


def fm_get(fm, key, default=None):
    """Naively read the value of key from a frontmatter string (only the keys this harness uses)."""
    m = re.search(rf'^{key}:\s*(.+?)\s*$', fm, re.M)
    if not m:
        return default
    v = m.group(1)
    if v.startswith('"') and v.endswith('"'):
        v = v[1:-1].replace('\\\\', '\\')
    return v


def parse_target(fm):
    t = fm_get(fm, 'target', 'last_message')
    m = re.search(r'path:\s*"([^"]+)"', t)
    if m:
        return ('file', m.group(1))
    return (t, None)


def load_case(case_dir):
    fm, body = split_frontmatter(os.path.join(case_dir, 'prompt.md'))
    case = {
        'dir': case_dir,
        'id': os.path.basename(case_dir),
        'name': fm_get(fm, 'name', os.path.basename(case_dir)),
        'max_turns': int(fm_get(fm, 'max_turns', '50')),
        'timeout': int(fm_get(fm, 'timeout_seconds', '1800')),
        'prompt': body,
        'add_dirs': [],
        'graders': [],
    }
    cy = os.path.join(case_dir, 'case.yaml')
    if os.path.exists(cy):
        case['add_dirs'] = re.findall(r'"([^"]+)"', re.search(
            r'add_dirs:\s*\[(.*?)\]', open(cy, encoding='utf-8').read(), re.S
        ).group(1)) if 'add_dirs' in open(cy, encoding='utf-8').read() else []
    for g in sorted(glob.glob(os.path.join(case_dir, 'graders', '*.md'))):
        gfm, gbody = split_frontmatter(g)
        case['graders'].append({
            'id': os.path.basename(g)[:-3],
            'type': fm_get(gfm, 'type'),
            'pattern': fm_get(gfm, 'pattern'),
            'flags': fm_get(gfm, 'flags', ''),
            'match': fm_get(gfm, 'match', 'contains'),
            'path': fm_get(gfm, 'path'),
            'target': parse_target(gfm),
            'desc': gbody.splitlines()[0] if gbody else '',
        })
    return case


def validate(case):
    errs = []
    if not case['prompt']:
        errs.append('prompt body is empty')
    for g in case['graders']:
        if g['type'] not in ('regex', 'file_exists', 'tool_used', 'llm', 'tool_order', 'baseline'):
            errs.append(f"{g['id']}: unknown type {g['type']}")
        if g['type'] == 'regex':
            try:
                re.compile(g['pattern'] or '')
            except re.error as e:
                errs.append(f"{g['id']}: invalid pattern ({e})")
        if g['type'] == 'file_exists' and not g['path']:
            errs.append(f"{g['id']}: missing path")
    return errs


def grade(case, work, last_message):
    rows = []
    for g in case['graders']:
        if g['type'] in ('tool_used', 'llm', 'tool_order', 'baseline'):
            rows.append((g['id'], 'skipped', f"not supported by this runner ({g['type']})"))
            continue
        if g['type'] == 'file_exists':
            ok = bool(glob.glob(os.path.join(work, g['path'])))
            rows.append((g['id'], 'pass' if ok else 'FAIL', g['path']))
            continue
        # regex
        src, path = g['target']
        if src == 'file':
            fp = os.path.join(work, path)
            if not os.path.exists(fp):
                rows.append((g['id'], 'FAIL', f'{path} not found'))
                continue
            text = open(fp, encoding='utf-8', errors='replace').read()
        else:
            text = last_message
        flags = re.I if 'i' in (g['flags'] or '') else 0
        hit = bool(re.search(g['pattern'], text, flags))
        ok = (not hit) if g['match'] == 'not_contains' else hit
        rows.append((g['id'], 'pass' if ok else 'FAIL', g['match']))
    return rows


def run_case(case, out_root, model):
    work = os.path.join(out_root, case['id'], 'work')
    os.makedirs(work, exist_ok=True)
    for d in case['add_dirs']:
        src = os.path.join(case['dir'], d.rstrip('/'))
        shutil.copytree(src, os.path.join(work, os.path.basename(src)), dirs_exist_ok=True)
    skills = os.path.join(work, '.claude', 'skills')
    os.makedirs(skills, exist_ok=True)
    link = os.path.join(skills, SKILL_NAME)
    if not os.path.exists(link):
        os.symlink(SKILL_DIR, link)

    cmd = ['claude', '-p', case['prompt'],
           '--permission-mode', 'bypassPermissions',
           '--max-turns', str(case['max_turns'])]
    if model:
        cmd += ['--model', model]
    print(f"\n== {case['id']} ==  (timeout {case['timeout']}s, max_turns {case['max_turns']})")
    try:
        r = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                           timeout=case['timeout'])
        last_message = r.stdout
    except subprocess.TimeoutExpired:
        last_message = ''
        print('  ⚠ timeout')
    open(os.path.join(out_root, case['id'], 'last_message.txt'), 'w',
         encoding='utf-8').write(last_message)
    rows = grade(case, work, last_message)
    for gid, verdict, note in rows:
        print(f"  {verdict:8s} {gid:20s} {note}")
    scored = [v for _, v, _ in rows if v != 'skipped']
    score = scored.count('pass') / len(scored) if scored else 0.0
    print(f"  score: {score:.2f} ({scored.count('pass')}/{len(scored)})")
    return {'case': case['id'], 'score': score,
            'graders': [{'id': g, 'verdict': v, 'note': n} for g, v, n in rows]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--case', help='run only the case with this ID')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--model', help='model to pass to claude -p')
    a = ap.parse_args()

    cases = [load_case(os.path.dirname(p))
             for p in sorted(glob.glob(os.path.join(HERE, '*', 'prompt.md')))]
    if a.case:
        cases = [c for c in cases if c['id'] == a.case]
    if not cases:
        print('no cases found'); sys.exit(1)

    bad = False
    for c in cases:
        errs = validate(c)
        mark = '⚠' if errs else '✓'
        print(f"{mark} {c['id']}: graders={len(c['graders'])} add_dirs={c['add_dirs']}")
        for e in errs:
            print(f"    {e}"); bad = True
    if a.dry_run or bad:
        sys.exit(1 if bad else 0)

    ts = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out_root = os.path.join(HERE, 'results', ts)
    os.makedirs(out_root, exist_ok=True)
    results = [run_case(c, out_root, a.model) for c in cases]
    json.dump({'timestamp': ts, 'skill': SKILL_NAME, 'results': results},
              open(os.path.join(out_root, 'results.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    print(f"\nresults: {os.path.join(out_root, 'results.json')}")


if __name__ == '__main__':
    main()
