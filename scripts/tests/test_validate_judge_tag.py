#!/usr/bin/env python3
"""Tests for validate_repo.py's judge tag check (plan 0036).

A case's `judge:<alias>` tag goes to the harness as --judge-model, so it must name a
model the harness takes (`haiku`, `sonnet`, `opus`), and a case names at most one.
Test names carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate_repo  # noqa: E402


class JudgeTag(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="judge-tag-"))
        self.skill = self.root / "skills" / "demo"

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def check(self, tags_line, case="c1"):
        d = self.skill / "evals" / case
        d.mkdir(parents=True, exist_ok=True)
        (d / "prompt.md").write_text(f"---\n{tags_line}\n---\n\nDo it.\n", encoding="utf-8")
        problems = []
        validate_repo.check_eval_tags(self.skill, "demo", problems)
        return problems

    def test_ac_93a_unknown_model_fails_naming_case_and_tag(self):
        problems = self.check("tags: [demo, judge:gpt-4]")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("evals/c1", problems[0])
        self.assertIn("judge:gpt-4", problems[0])

    def test_ac_93a_capitalised_alias_fails(self):
        self.assertEqual(len(self.check("tags: [judge:Sonnet]")), 1)

    def test_ac_93a_empty_alias_fails(self):
        self.assertEqual(len(self.check("tags: [judge:]")), 1)

    def test_ac_93a_exact_model_id_fails(self):
        self.assertEqual(len(self.check("tags: [judge:claude-sonnet-5-5]")), 1)

    def test_ac_93b_two_judge_tags_fail_naming_the_case(self):
        problems = self.check("tags: [judge:sonnet, judge:opus]")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("evals/c1", problems[0])
        self.assertIn("one judge", problems[0])

    def test_ac_93b_same_judge_twice_fails_too(self):
        self.assertEqual(len(self.check("tags: [judge:sonnet, judge:sonnet]")), 1)

    def test_ac_93c_known_alias_passes(self):
        self.assertEqual(self.check("tags: [demo, judge:sonnet]"), [])

    def test_ac_93c_block_style_known_alias_passes(self):
        self.assertEqual(self.check("tags:\n  - demo\n  - judge:haiku"), [])

    def test_ac_93c_block_style_unknown_alias_fails(self):
        self.assertEqual(len(self.check("tags:\n  - judge:gpt-4")), 1)

    def test_misspelt_judge_tag_fails_instead_of_reading_as_no_tag(self):
        for t in ("Judge:sonnet", "JUDGE:sonnet", "judges:sonnet", "judge_model:sonnet", "judgemodel:sonnet"):
            with self.subTest(t):
                self.assertEqual(len(self.check(f"tags: [demo, {t}]")), 1)

    def test_tag_that_only_starts_with_judge_is_checked(self):
        # `judgement:x` is not a judge tag; `judge-model:x` is a misspelt one and must not slip through.
        self.assertEqual(self.check("tags: [judgement]"), [])
        self.assertEqual(len(self.check("tags: [judge-model:sonnet]")), 1)


if __name__ == "__main__":
    unittest.main()
