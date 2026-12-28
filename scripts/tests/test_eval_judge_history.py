#!/usr/bin/env python3
"""Tests for eval_history.py's judge handling (plan 0036): the `judge` reader and
`trend`'s note when a case's judge changed since the last comparable record, so a
score that moved because the judge did isn't read as the skill changing.
Test names carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import json, shutil, subprocess, sys, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import init_repo, write  # noqa: E402


def line(date, c1_with, judge=None, blinded=True, case_name="c1"):
    case = {"with": c1_with, "without": None, "runs": 1, "failed_runs": 0, **({"judge": judge} if judge else {})}
    return json.dumps({"date": date, "skill": "demo", "version": "1.0.0", "tree": "a" * 40, "claude": "x",
                       "platform": "linux", "runs": 1, "ablation": "none", "cases": {case_name: case},
                       "skipped": [], "mean_with": c1_with, "mean_delta": None, "passed": c1_with >= 0.8,
                       **({"blinded": True} if blinded else {})})


class JudgeHistory(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("judge-hist-")
        (Path(self.repo) / "scripts").mkdir()
        shutil.copy(SCRIPTS / "eval_history.py", Path(self.repo) / "scripts")
        shutil.copy(SCRIPTS / "validate_repo.py", Path(self.repo) / "scripts")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def py(self, *args):
        return subprocess.run([sys.executable, "scripts/eval_history.py", *args], cwd=self.repo,
                              capture_output=True, text=True)

    def trend(self, *lines):
        write(self.repo, "evals-history/demo.jsonl", "\n".join(lines) + "\n")
        r = self.py("trend", "demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [l for l in r.stdout.splitlines() if l.startswith("  2026")]

    def test_ac_94a_trend_notes_a_case_whose_judge_changed(self):
        rows = self.trend(line("2026-12-01T00:00:00Z", 0.333), line("2026-12-02T00:00:00Z", 1.0, judge="sonnet"))
        self.assertNotIn("judge changed", rows[0])
        self.assertIn("judge changed: c1", rows[1])

    def test_ac_94b_same_judge_twice_has_no_note(self):
        rows = self.trend(line("2026-12-01T00:00:00Z", 0.9, judge="sonnet"),
                          line("2026-12-02T00:00:00Z", 1.0, judge="sonnet"))
        self.assertFalse(any("judge changed" in r for r in rows), rows)

    def test_judge_dropped_back_to_the_default_is_a_change_too(self):
        rows = self.trend(line("2026-12-01T00:00:00Z", 1.0, judge="sonnet"), line("2026-12-02T00:00:00Z", 0.5))
        self.assertIn("judge changed: c1", rows[1])

    def test_judge_change_is_noted_across_a_line_that_skipped_the_case(self):
        # c1 is needs-bash: the native Windows line in between ran only c2.
        rows = self.trend(line("2026-12-01T00:00:00Z", 0.333),
                          line("2026-12-02T00:00:00Z", 1.0, case_name="c2"),
                          line("2026-12-03T00:00:00Z", 1.0, judge="sonnet"))
        self.assertIn("judge changed: c1", rows[2])

    def test_unblinded_and_blinded_records_are_never_compared_for_judge_either(self):
        rows = self.trend(line("2026-12-01T00:00:00Z", 1.0, judge="sonnet", blinded=False),
                          line("2026-12-02T00:00:00Z", 1.0))
        self.assertFalse(any("judge changed" in r for r in rows), rows)

    def judge_of(self, tags_line):
        write(self.repo, "p/prompt.md", f"---\n{tags_line}\n---\nDo it.\n")
        r = self.py("judge", "--prompt", "p/prompt.md")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_judge_reader_prints_the_alias_flow_and_block_style(self):
        self.assertEqual(self.judge_of("tags: [demo, judge:sonnet]"), "sonnet")
        self.assertEqual(self.judge_of("tags:\n  - judge:opus"), "opus")

    def test_judge_reader_prints_nothing_without_a_judge_tag(self):
        self.assertEqual(self.judge_of("tags: [demo, boundary:AC-1]"), "")
        self.assertEqual(self.judge_of("description: none"), "")

    def test_both_scripts_accept_the_same_models(self):
        sys.path.insert(0, str(SCRIPTS))
        import eval_history, validate_repo  # noqa: E401
        self.assertEqual(eval_history.JUDGE_MODELS, validate_repo.JUDGE_MODELS)
        self.assertEqual(eval_history.JUDGE_LIKE, validate_repo.JUDGE_LIKE.pattern)

    def test_judge_reader_refuses_an_unknown_alias(self):
        write(self.repo, "p/prompt.md", "---\ntags: [judge:gpt-4]\n---\nDo it.\n")
        r = self.py("judge", "--prompt", "p/prompt.md")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("judge:gpt-4", r.stderr)

    def test_judge_reader_refuses_what_validate_repo_refuses(self):
        for tags_line in ("tags: [judge:sonnet, judge:sonnet]", "tags: [judge:sonnet, judge:opus]",
                          "tags: [judge:Sonnet]", "tags: [judge:]", "tags: [Judge:sonnet]",
                          "tags: [judges:sonnet]", "tags: [judge_model:sonnet]"):
            with self.subTest(tags_line):
                write(self.repo, "p/prompt.md", f"---\n{tags_line}\n---\nDo it.\n")
                r = self.py("judge", "--prompt", "p/prompt.md")
                self.assertEqual(r.returncode, 2, r.stdout)
                self.assertEqual(r.stdout, "")

    def test_judge_reader_leaves_a_word_that_only_starts_with_judge(self):
        self.assertEqual(self.judge_of("tags: [judgement]"), "")


if __name__ == "__main__":
    unittest.main()
