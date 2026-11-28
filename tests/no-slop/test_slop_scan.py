"""Run with: python3 -m unittest discover tests/no-slop"""

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "no-slop" / "scripts"
SCAN = SCRIPTS / "slop_scan.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SCRIPTS))

import slop_scan  # noqa: E402
from slop import actionlint, clippy, eslint, golangci, ruff, shellcheck, sqlfluff, swiftlint, tflint, zizmor  # noqa: E402
from slop.diff import parse_diff  # noqa: E402
from slop.languages import LANGUAGES  # noqa: E402

ADAPTERS = (actionlint, clippy, eslint, golangci, ruff, shellcheck, sqlfluff, swiftlint, tflint, zizmor)
FIXTURE_OF = {
    "actionlint": "actionlint.json", "clippy": "clippy.jsonl", "eslint": "eslint.json",
    "golangci-lint": "golangci.json", "ruff": "ruff.json", "shellcheck": "shellcheck.json",
    "sqlfluff": "sqlfluff.json", "swiftlint": "swiftlint.json", "tflint": "tflint.json", "zizmor": "zizmor.json",
}


def scan(*args, cwd=None):
    return subprocess.run([sys.executable, str(SCAN), *map(str, args)], capture_output=True, text=True, cwd=cwd,
                          check=False)


def locations(stdout):
    return [line.split("  ", 1)[0] for line in stdout.splitlines()]


class RegexFallback(unittest.TestCase):
    def test_each_language_reports_exactly_its_expected_hits(self):
        for diff in sorted((FIXTURES / "regex").glob("*.diff")):
            with self.subTest(diff.stem):
                r = scan("--no-linters", "--diff-file", diff)
                self.assertEqual(r.returncode, 1, r.stderr)
                expected = diff.with_suffix(".expected").read_text().splitlines()
                self.assertEqual(locations(r.stdout), expected)

    def test_every_regex_rule_has_a_fixture_hit(self):
        hit = {line.split(" regex:", 1)[1] for f in (FIXTURES / "regex").glob("*.expected")
               for line in f.read_text().splitlines()}
        for lang in LANGUAGES:
            for rule in lang.rules:
                self.assertIn(rule.id, hit, f"{lang.name}: {rule.id} has no fixture")

    def test_every_language_has_its_reference_and_a_skill_link(self):
        skill = (SCRIPTS.parent / "SKILL.md").read_text()
        for lang in LANGUAGES:
            self.assertTrue((SCRIPTS.parent / "references" / lang.reference).is_file(), lang.reference)
            self.assertIn(f"(references/{lang.reference})", skill)

    def test_clean_diff_has_no_hits_but_reports_the_skipped_linters(self):
        r = scan("--no-linters", "--diff-file", FIXTURES / "clean.diff")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertEqual(r.stderr.splitlines(), ["not performed: ruff: --no-linters",
                                                 "not performed: eslint: --no-linters"])

    def test_default_base_includes_uncommitted_changes(self):
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                               cwd=repo, check=True, capture_output=True)

            git("init", "-q", "-b", "main")
            Path(repo, "a.py").write_text("x = 1\n")
            git("add", "a.py")
            git("commit", "-q", "-m", "base")
            git("checkout", "-q", "-b", "feature")
            Path(repo, "a.py").write_text("x = 1\ntry:\n    x()\nexcept:\n    raise\n")

            r = scan("--no-linters", cwd=repo)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertEqual(locations(r.stdout), ["a.py:4 regex:py/bare-except"])


def fake_run_tool(root, fail=None):
    """Serve each linter's saved output, with `{root}` pointing at the temp checkout."""
    def run(cmd, cwd, ok_codes=(0,)):
        exe = Path(cmd[0]).name
        if fail == exe:
            raise slop_scan.NotPerformedError("exit 3: boom")
        if "help" in cmd:
            stdout = "".join(f"{name}: x\n" for name in golangci_known())
        elif "locate-project" in cmd:
            stdout = f"{root}/rustcrate/Cargo.toml\n"
        else:
            tool = "clippy" if exe == "cargo" else exe
            stdout = (FIXTURES / "linters" / FIXTURE_OF[tool]).read_text().replace("{root}", str(root))
        return subprocess.CompletedProcess(cmd, 0, stdout, "")
    return run


def golangci_known():
    return [r for lang in LANGUAGES for linter in lang.linters if linter.tool is golangci
            for r in linter.rules if r != "modernize"]


class LinterAdapters(unittest.TestCase):
    """Canned linter output through each adapter, the added-line filter, and the report."""

    def run_scan(self, fail=None):
        diff = (FIXTURES / "linters" / "realrun.diff").read_text()
        changes = parse_diff(diff)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for path in changes:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text("")
            for marker in ("gosvc/go.mod", "rustcrate/Cargo.toml"):
                (root / marker).write_text("")
            patches = [mock.patch.object(a, "run_tool", fake_run_tool(root, fail)) for a in ADAPTERS]
            patches += [mock.patch.object(a, "require", lambda tool: tool) for a in ADAPTERS
                        if hasattr(a, "require")]
            for p in patches:
                p.start()
            try:
                return slop_scan.scan(changes, root, use_linters=True)
            finally:
                for p in patches:
                    p.stop()

    def test_keeps_selected_rules_on_added_lines_only(self):
        hits, not_performed, notes = self.run_scan()
        linter_hits = [f"{f.path}:{f.line} {f.source}:{f.rule}" for f in hits if f.source != "regex"]
        self.assertEqual(linter_hits, [
            ".github/workflows/ci.yml:9 actionlint:action",
            ".github/workflows/ci.yml:9 actionlint:shellcheck:SC2086",
            ".github/workflows/ci.yml:9 zizmor:unpinned-uses",
            "app.py:8 ruff:E722",
            "app.py:8 ruff:S110",
            "db/q.sql:2 sqlfluff:AM04",
            "db/q.sql:2 sqlfluff:ST10",
            "gosvc/svc.go:10 golangci-lint:errcheck",
            "infra/main.tf:5 tflint:terraform_typed_variables",
            "ios/Keep.swift:2 swiftlint:force_try",
            "rustcrate/src/lib.rs:6 clippy:unwrap_used",
            "scripts/run.sh:5 shellcheck:SC2006",
            "web/keep.mjs:2 eslint:no-empty",
        ])
        self.assertEqual(not_performed, [])
        self.assertIn("golangci-lint: linter modernize unknown to this golangci-lint, skipped", notes)

    def test_linter_rules_switch_off_their_regex_stand_ins(self):
        hits, _, _ = self.run_scan()
        stand_ins = [f"{f.path}:{f.line} {f.rule}" for f in hits if f.source == "regex"]
        self.assertNotIn("gosvc/svc.go:10 go/blank-error", stand_ins)
        self.assertNotIn(".github/workflows/ci.yml:9 gha/unpinned-uses", stand_ins)

    def test_failed_linter_is_not_performed_and_its_stand_ins_run(self):
        hits, not_performed, _ = self.run_scan(fail="ruff")
        self.assertIn("ruff: exit 3: boom", not_performed)
        self.assertIn("app.py:8 regex:py/bare-except", [f"{f.path}:{f.line} {f.source}:{f.rule}" for f in hits])

    def test_missing_linter_exits_two_when_nothing_else_hits(self):
        diff = "--- a/x.sql\n+++ b/x.sql\n@@ -0,0 +1 @@\n+SELECT id FROM t ORDER BY id;\n"
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "x.sql").write_text("SELECT id FROM t ORDER BY id;\n")
            Path(tmp, "d.diff").write_text(diff)
            with mock.patch("shutil.which", return_value=None):
                out, err = io.StringIO(), io.StringIO()
                with redirect_stdout(out), redirect_stderr(err), mock.patch.object(
                        sys, "argv", ["slop_scan", "--diff-file", str(Path(tmp, "d.diff"))]), \
                        mock.patch("pathlib.Path.cwd", return_value=Path(tmp)):
                    code = slop_scan.main()
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertEqual(err.getvalue(), "not performed: sqlfluff: not installed\n")


class ParseFailures(unittest.TestCase):
    """A file the linter could not read is reported, never passed."""

    def test_ruff_syntax_error(self):
        out = ruff.parse('[{"code": "invalid-syntax", "filename": "a.py", "message": "Expected x",'
                         ' "location": {"row": 1}}]', "/r")
        self.assertEqual((out.findings, out.skipped), ([], {"/r/a.py": "syntax error: Expected x"}))

    def test_eslint_ignored_and_unparsable_files(self):
        out = eslint.parse('[{"filePath": "/r/a.ts", "messages": [{"ruleId": null, "severity": 1,'
                           ' "message": "File ignored because no matching configuration was supplied."}]},'
                           ' {"filePath": "/r/b.js", "messages": [{"ruleId": null, "fatal": true,'
                           ' "message": "Unexpected token"}]}]', {"no-empty"})
        self.assertEqual(out.skipped, {
            "/r/a.ts": "File ignored because no matching configuration was supplied.",
            "/r/b.js": "parse error: Unexpected token",
        })

    def test_shellcheck_parse_error(self):
        out = shellcheck.parse('{"comments": [{"file": "a.sh", "line": 4, "level": "error", "code": 1073,'
                               ' "message": "Couldn\'t parse"}]}', "/r", {2006})
        self.assertEqual(out.skipped, {"/r/a.sh": "parse error: SC1073 Couldn't parse"})

    def test_clippy_build_error(self):
        line = ('{"reason": "compiler-message", "message": {"level": "error", "message": "expected `;`",'
                ' "code": null, "spans": []}}')
        self.assertEqual(clippy.parse(line, "/r"), ([], ["expected `;`"]))

    def test_golangci_typecheck(self):
        out = golangci.parse('{"Issues": [{"FromLinter": "typecheck", "Text": "undefined: x",'
                             ' "Pos": {"Filename": "/r/a.go", "Line": 3}}]}', "/r")
        self.assertEqual(out.skipped, {"/r/a.go": "does not build: undefined: x"})

    def test_sqlfluff_unparsable(self):
        out = sqlfluff.parse('[{"filepath": "q.sql", "violations": [{"code": "PRS", "start_line_no": 1,'
                             ' "description": "Line 1: found unparsable section"}]}]', "/r")
        self.assertEqual(out.skipped, {"/r/q.sql": "cannot parse: Line 1: found unparsable section"})

    def test_tflint_errors(self):
        with self.assertRaisesRegex(slop_scan.NotPerformedError, "plugin not found"):
            tflint.parse('{"issues": [], "errors": [{"message": "plugin not found"}]}', "/r")


if __name__ == "__main__":
    unittest.main()
