#!/usr/bin/env python3
"""Integration tests for the base check in scripts/eval_history.py (ledger item 0009).

`eval-run.sh --base <ref>` runs each added or changed case against the skill
text at <ref>; these tests cover the parts that decide, with real git in a
throwaway repo and fake eval result JSON in place of claude runs:
`changed-cases` (which cases run on the base), `base-check` (a case that
passes there needs the `passes-on-base` tag), `record --base-result` and
`covered` (what the pre-push hook accepts). Test names carry the AC ids from
plan 0016.

  python3 -m unittest discover -s scripts/tests -v
"""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def write(repo, rel, text):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def result(case, scores, error=None):
    arms = [{"score": s, **({"error": error} if error else {})} for s in scores]
    return {"claudeVersion": "test", "startedAt": "2026-12-23T00:00:00Z",
            "cases": [{"name": case, "arms": {"with": arms}}]}


class EvalBase(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="eval-base-")
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "config", "commit.gpgsign", "false")
        (Path(self.repo) / "scripts").mkdir()
        shutil.copy(SCRIPTS / "eval_history.py", Path(self.repo) / "scripts")
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(self.repo, "skills/demo/SKILL.md", "# demo\n")
        write(self.repo, "skills/demo/evals/kept/prompt.md", "---\ntags: [demo]\n---\nKept.\n")
        write(self.repo, "skills/demo/evals/changed/prompt.md", "---\ntags: [demo]\n---\nChanged.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/x")
        self.results = Path(self.repo) / "results"
        self.results.mkdir()

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def py(self, *args, stdin=None):
        return subprocess.run([sys.executable, "scripts/eval_history.py", *args], cwd=self.repo,
                              capture_output=True, text=True, input=stdin)

    def base_check(self, *cases):
        return self.py("base-check", "--skill", "demo", "--results", str(self.results),
                       "--out", str(self.results / "_base.json"), *cases)

    def test_ac_43d_changed_cases_lists_only_added_and_changed(self):
        write(self.repo, "skills/demo/evals/changed/graders/g.md", "---\ntype: llm\n---\nPASS if X.\n")
        write(self.repo, "skills/demo/evals/added/prompt.md", "---\ntags: [demo]\n---\nAdded.\n")
        git(self.repo, "add", "skills/demo/evals/changed")
        git(self.repo, "commit", "-qm", "change one, add one (added left untracked)")
        r = self.py("changed-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(r.stdout.split()), ["added", "changed"])

    def test_ac_43d_deleted_case_is_not_run(self):
        git(self.repo, "rm", "-rq", "skills/demo/evals/changed")
        git(self.repo, "commit", "-qm", "drop")
        r = self.py("changed-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.stdout.split(), [])

    def test_ac_43a_passing_on_base_without_tag_fails(self):
        (self.results / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("changed", r.stdout)
        self.assertIn("passes-on-base", r.stdout)

    def test_ac_43b_passing_on_base_with_tag_passes_and_is_recorded(self):
        write(self.repo, "skills/demo/evals/changed/prompt.md", "---\ntags: [demo, passes-on-base]\n---\nChanged.\n")
        (self.results / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        base = json.loads((self.results / "_base.json").read_text())
        self.assertEqual(base["passes_on_base"], ["changed"])
        run = self.results / "run"
        run.mkdir()
        (run / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        hist = Path(self.repo) / "hist.jsonl"
        r = self.py("record", "--skill", "demo", "--tree", "abc123", "--runs", "1", "--ablation", "none",
                    "--out", str(hist), "--base", self.base, "--base-result", str(self.results / "_base.json"),
                    str(run / "changed.json"))
        self.assertEqual(r.returncode, 0, r.stderr)
        line = json.loads(hist.read_text().splitlines()[-1])
        self.assertTrue(line["base_checked"])
        self.assertEqual(line["passes_on_base"], ["changed"])

    def test_ac_43b_tag_must_be_in_tags_not_prose(self):
        write(self.repo, "skills/demo/evals/changed/prompt.md", "---\ndescription: \"not a passes-on-base case\"\ntags: [demo]\n---\nChanged.\n")
        (self.results / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_ac_43c_failing_on_base_needs_no_tag(self):
        (self.results / "changed.json").write_text(json.dumps(result("changed", [0.5])))
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        base = json.loads((self.results / "_base.json").read_text())
        self.assertEqual(base["failed_on_base"], ["changed"])

    def test_api_error_on_base_is_not_a_failure_on_base(self):
        (self.results / "changed.json").write_text(json.dumps(result("changed", [0.0], error="exit 1: 401")))
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("not run", r.stdout)

    def test_missing_result_is_not_run(self):
        r = self.base_check("changed")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("not run", r.stdout)

    def hist(self, **extra):
        line = {"tree": "abc123", "passed": True, **extra}
        return json.dumps(line) + "\n"

    def covered(self, stdin, need=True):
        args = ["covered", "--tree", "abc123"] + (["--need-base", "--push-base", self.base] if need else [])
        return self.py(*args, stdin=stdin)

    def test_ac_43e_record_without_base_check_not_accepted_when_needed(self):
        self.assertEqual(self.covered(self.hist()).returncode, 1)

    def test_ac_43e_record_with_base_check_against_push_base_accepted(self):
        self.assertEqual(self.covered(self.hist(base_checked=True, base=self.base)).returncode, 0)

    def test_ac_43e_base_checked_against_a_later_commit_not_accepted(self):
        write(self.repo, "skills/demo/SKILL.md", "# demo\n\nThe change.\n")
        git(self.repo, "commit", "-qam", "the change")
        head = git(self.repo, "rev-parse", "HEAD").strip()
        self.assertEqual(self.covered(self.hist(base_checked=True, base=head)).returncode, 1)

    def test_ac_43e_record_without_base_check_fine_when_not_needed(self):
        self.assertEqual(self.covered(self.hist(), need=False).returncode, 0)

    def test_ac_43e_failed_record_not_accepted(self):
        line = json.dumps({"tree": "abc123", "passed": False, "base_checked": True, "base": self.base}) + "\n"
        self.assertEqual(self.covered(line).returncode, 1)

    def test_ac_43e_other_tree_not_accepted(self):
        r = self.py("covered", "--tree", "zzz", "--need-base", "--push-base", self.base,
                    stdin=self.hist(base_checked=True, base=self.base))
        self.assertEqual(r.returncode, 1)

    def test_cases_skipped_here_are_not_run_and_fail_the_check(self):
        r = self.py("base-check", "--skill", "demo", "--results", str(self.results),
                    "--out", str(self.results / "_base.json"), "--not-run", "changed")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(json.loads((self.results / "_base.json").read_text())["ok"])

    def test_record_with_failed_base_check_is_not_passed(self):
        (self.results / "_base.json").write_text(json.dumps({"ok": False, "passes_on_base": [], "not_run": ["changed"]}))
        run = self.results / "run"
        run.mkdir()
        (run / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        hist = Path(self.repo) / "hist.jsonl"
        self.py("record", "--skill", "demo", "--tree", "abc123", "--runs", "1", "--ablation", "none", "--out", str(hist),
                "--base", "HEAD", "--base-result", str(self.results / "_base.json"), str(run / "changed.json"))
        line = json.loads(hist.read_text().splitlines()[-1])
        self.assertFalse(line["passed"])
        self.assertEqual(line["base"], git(self.repo, "rev-parse", "HEAD").strip())

    def test_score_at_threshold_counts_as_passing_on_base(self):
        (self.results / "changed.json").write_text(json.dumps(result("changed", [0.8])))
        self.assertEqual(self.base_check("changed").returncode, 1)

    def test_block_list_tag_counts(self):
        write(self.repo, "skills/demo/evals/changed/prompt.md", "---\ntags:\n  - demo\n  - 'passes-on-base'\n---\nChanged.\n")
        (self.results / "changed.json").write_text(json.dumps(result("changed", [1.0])))
        self.assertEqual(self.base_check("changed").returncode, 0)

    def test_grader_deleted_from_surviving_case_makes_it_changed(self):
        write(self.repo, "skills/demo/evals/changed/graders/strict.md", "---\ntype: llm\n---\nFAIL unless X.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "strict")
        base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "rm", "-q", "skills/demo/evals/changed/graders/strict.md")
        git(self.repo, "commit", "-qm", "drop it")
        r = self.py("changed-cases", "--skill", "demo", "--base", base)
        self.assertEqual(r.stdout.split(), ["changed"])


if __name__ == "__main__":
    unittest.main()
