#!/usr/bin/env python3
"""Tests for validate_repo.py's prereg check (roadmap item 24, plan 0035).

An experiment runs from experiments/<id>-<slug>.yaml, fixed before it runs: the
control arm (the skill's own text), each variant's arm file, the trial count and
the thresholds. Each test writes a prereg into a temp repo root and runs the
check on it. Test names carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate_repo  # noqa: E402

VALID = """\
skill: review-pass
control: full
negative_control: minimal
variants:
  domain-only: experiments/0001-review-pass-prose/domain-only.md
  minimal: experiments/0001-review-pass-prose/minimal.md
trials: 3
floor: 0.15
promote_if: gap >= 0.15
"""


class PreregCheck(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="prereg-"))
        (self.root / "skills" / "review-pass").mkdir(parents=True)
        arms = self.root / "experiments" / "0001-review-pass-prose"
        arms.mkdir(parents=True)
        for f in ("domain-only.md", "minimal.md"):
            (arms / f).write_text("# arm\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def check(self, text, name="0001-review-pass-prose.yaml"):
        (self.root / "experiments" / name).write_text(text, encoding="utf-8")
        problems = []
        validate_repo.check_experiments(self.root, problems)
        return problems

    def test_ac_87a_no_control_and_one_trial_fail(self):
        text = VALID.replace("control: full\n", "").replace("negative_control: minimal\n", "") \
                    .replace("trials: 3", "trials: 1")
        problems = "\n".join(self.check(text))
        self.assertIn("no unchanged control", problems)
        self.assertIn("trials must be at least 2", problems)

    def test_valid_prereg_passes(self):
        self.assertEqual(self.check(VALID), [])

    def test_missing_arm_file_fails(self):
        problems = self.check(VALID.replace("minimal.md\ntrials", "gone.md\ntrials"))
        self.assertTrue(any("gone.md" in p and "does not exist" in p for p in problems), problems)

    def test_unparseable_prereg_fails_naming_the_file(self):
        problems = self.check("skill: review-pass\nvariants: [a, {b: c}\n")
        self.assertTrue(any("0001-review-pass-prose.yaml" in p for p in problems), problems)

    def test_non_numeric_threshold_fails(self):
        problems = self.check(VALID.replace("gap >= 0.15", "gap >= lots"))
        self.assertTrue(any("promote_if" in p for p in problems), problems)

    def test_negative_control_must_be_a_variant_and_needs_a_floor(self):
        problems = self.check(VALID.replace("negative_control: minimal", "negative_control: nope")
                                   .replace("floor: 0.15\n", ""))
        joined = "\n".join(problems)
        self.assertIn("negative_control", joined)
        self.assertIn("floor", joined)

    def test_unknown_skill_fails(self):
        problems = self.check(VALID.replace("skill: review-pass", "skill: ghost"))
        self.assertTrue(any("ghost" in p for p in problems), problems)

    def test_control_cannot_also_be_a_variant(self):
        problems = self.check(VALID.replace("  minimal:", "  full: experiments/0001-review-pass-prose/minimal.md\n  minimal:"))
        self.assertTrue(any("control" in p for p in problems), problems)

    def test_no_experiments_dir_is_fine(self):
        shutil.rmtree(self.root / "experiments")
        problems = []
        validate_repo.check_experiments(self.root, problems)
        self.assertEqual(problems, [])

    def test_arm_file_outside_the_experiment_folder_fails(self):
        (self.root / "skills" / "review-pass" / "alt.md").write_text("# alt\n", encoding="utf-8")
        problems = self.check(VALID.replace("experiments/0001-review-pass-prose/minimal.md", "skills/review-pass/alt.md"))
        self.assertTrue(any("alt.md" in p and "must sit in experiments/0001-review-pass-prose/" in p for p in problems), problems)

    def test_arm_file_climbing_out_of_the_folder_fails(self):
        problems = self.check(VALID.replace("0001-review-pass-prose/minimal.md", "0001-review-pass-prose/../0002-x/minimal.md"))
        self.assertTrue(any("must sit in" in p for p in problems), problems)

    def test_arm_file_with_a_space_fails(self):
        (self.root / "experiments" / "0001-review-pass-prose" / "min imal.md").write_text("# a\n", encoding="utf-8")
        problems = self.check(VALID.replace("minimal.md\ntrials", "min imal.md\ntrials"))
        self.assertTrue(any("no spaces" in p for p in problems), problems)

    def test_empty_value_is_a_problem_not_a_crash(self):
        for key in ("trials", "skill", "floor", "negative_control"):
            with self.subTest(key=key):
                lines = [f"{key}:" if l.startswith(f"{key}:") else l for l in VALID.splitlines()]
                problems = self.check("\n".join(lines) + "\n")
                self.assertTrue(any(f"`{key}` has no value" in p for p in problems), problems)

    def test_control_name_with_a_space_fails(self):
        problems = self.check(VALID.replace("control: full", "control: full text", 1))
        self.assertTrue(any("control `full text` must be" in p for p in problems), problems)

    def test_yml_prereg_fails(self):
        problems = self.check(VALID, name="0002-review-pass-prose.yml")
        self.assertTrue(any("0002-review-pass-prose.yml" in p and ".yaml" in p for p in problems), problems)

    def test_cases_key_is_unknown(self):
        problems = self.check(VALID + "cases: c1 c3\n")
        self.assertTrue(any("unknown key `cases`" in p for p in problems), problems)

    def test_repeated_key_fails(self):
        problems = self.check(VALID + "trials: 5\n")
        self.assertTrue(any("repeats a key" in p for p in problems), problems)

    def test_non_integer_trials_fail(self):
        for value in ("2.5", "abc", "-3"):
            with self.subTest(value=value):
                problems = self.check(VALID.replace("trials: 3", f"trials: {value}"))
                self.assertTrue(any("trials must be at least 2" in p for p in problems), problems)

    def test_keep_if_malformed_fails_and_well_formed_passes(self):
        self.assertTrue(any("keep_if" in p for p in self.check(VALID + "keep_if: gap is big\n")))
        self.assertEqual(self.check(VALID + "keep_if: gap > 0.1\n"), [])

    def test_comments_blank_lines_and_quotes_are_read(self):
        text = "# the prose test\n\n" + VALID.replace("trials: 3", 'trials: "3"  # three runs each')
        self.assertEqual(self.check(text), [])

    def test_two_preregs_sharing_an_id_fail(self):
        self.check(VALID)
        problems = self.check(VALID, name="0001-another.yaml")
        self.assertTrue(any("id 0001 is also" in p for p in problems), problems)

    def test_find_prereg_takes_only_a_4_digit_id(self):
        (self.root / "experiments" / "0001-review-pass-prose.yaml").write_text(VALID, encoding="utf-8")
        self.assertIsNotNone(validate_repo.find_prereg(self.root, "0001"))
        for bad in ("000?", "0*", "1", "00001", "0001-review-pass-prose"):
            with self.subTest(bad=bad):
                self.assertIsNone(validate_repo.find_prereg(self.root, bad))


class ValidateRepoRun(unittest.TestCase):
    """validate_repo.py itself runs the prereg check (AC-87a: "when validate_repo.py runs")."""

    def test_ac_87a_validate_repo_run_fails_on_an_invalid_prereg(self):
        import json, subprocess
        repo = Path(tempfile.mkdtemp(prefix="prereg-run-"))
        self.addCleanup(shutil.rmtree, repo, True)
        (repo / "scripts").mkdir()
        shutil.copy(Path(validate_repo.__file__), repo / "scripts")
        files = {
            "skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\n# demo\n",
            "skills/demo/.claude-plugin/plugin.json": '{"name": "demo", "version": "1.0.0"}\n',
            ".claude-plugin/marketplace.json": json.dumps({"metadata": {"version": "1.0.0"}, "plugins": [
                {"name": "demo", "source": "./skills/demo", "version": "1.0.0"}]}),
        }
        for rel, text in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text, encoding="utf-8")
        run = lambda: subprocess.run([sys.executable, "scripts/validate_repo.py"], cwd=repo, capture_output=True, text=True)
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)
        (repo / "experiments").mkdir()
        (repo / "experiments" / "0001-demo-prose.yaml").write_text(
            "skill: demo\nvariants:\n  minimal: experiments/0001-demo-prose/minimal.md\ntrials: 1\npromote_if: gap >= 0.15\n",
            encoding="utf-8")
        r = run()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("no unchanged control", r.stdout)
        self.assertIn("trials must be at least 2", r.stdout)


if __name__ == "__main__":
    unittest.main()
