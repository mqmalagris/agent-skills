#!/usr/bin/env python3
"""Tests for eval_history.py's blinded and experiment records (roadmap item 24, plan 0035).

`record --blinded` marks a run made from a staged copy; `trend` never compares a
blinded record with an unblinded one. `record --experiment ID --arm A` marks an
arm of a prereg'd experiment, and `incomplete` when an arm came back short of its
trials. Each test writes result files into a throwaway repo and runs the script
as a subprocess. Test names carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import json, shutil, subprocess, sys, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


class BlindedAndExperimentRecords(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("eval-exp-")
        (Path(self.repo) / "scripts").mkdir()
        shutil.copy(SCRIPTS / "eval_history.py", Path(self.repo) / "scripts")
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(self.repo, "skills/demo/SKILL.md", "# demo\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.hist = Path(self.repo) / "evals-history" / "demo.jsonl"
        self.n = 0

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def py(self, *args):
        return subprocess.run([sys.executable, "scripts/eval_history.py", *args], cwd=self.repo,
                              capture_output=True, text=True)

    def result(self, scores, date="2026-12-24T00:00:00Z"):
        self.n += 1
        f = Path(self.repo) / f"r{self.n}.json"
        f.write_text(json.dumps({"claudeVersion": "fake", "startedAt": date, "cases": [
            {"name": name, "arms": {"with": [{"score": s} for s in runs]}} for name, runs in scores.items()]}))
        return str(f)

    def record(self, scores, *extra, runs="1", date="2026-12-24T00:00:00Z"):
        r = self.py("record", "--skill", "demo", "--tree", "abc123", "--runs", runs, "--ablation", "none",
                    "--out", str(self.hist), *extra, self.result(scores, date))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(self.hist.read_text().splitlines()[-1])

    def test_ac_90a_first_blinded_record_is_a_new_baseline_not_a_drop(self):
        self.record({"c1": [1.0]}, date="2026-12-01T00:00:00Z")
        self.record({"c1": [0.8]}, "--blinded", date="2026-12-24T00:00:00Z")
        r = self.py("trend", "demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        blinded_row = next(l for l in r.stdout.splitlines() if "2026-12-24" in l)
        self.assertIn("new baseline", blinded_row)
        self.assertNotIn("-0.20", r.stdout)

    def test_trend_compares_blinded_records_with_each_other(self):
        self.record({"c1": [1.0]}, "--blinded", date="2026-12-20T00:00:00Z")
        self.record({"c1": [0.8]}, "--blinded", date="2026-12-24T00:00:00Z")
        r = self.py("trend", "demo")
        row = next(l for l in r.stdout.splitlines() if "2026-12-24" in l)
        self.assertIn("-0.20", row)

    def test_record_without_the_flag_is_not_marked_blinded(self):
        line = self.record({"c1": [1.0]})
        self.assertNotIn("blinded", line)

    def arm(self, scores, expected, runs="2", date="2026-12-24T00:00:00Z"):
        return self.record(scores, "--blinded", "--experiment", "0001", "--arm", "minimal",
                           "--experiment-run", "20261224T000000Z", "--expected", expected, runs=runs, date=date)

    def test_experiment_arm_is_recorded(self):
        line = self.arm({"c1": [1.0, 1.0]}, "c1")
        self.assertEqual((line["experiment"], line["arm"], line["experiment_run"]),
                         ("0001", "minimal", "20261224T000000Z"))
        self.assertNotIn("incomplete", line)

    def test_arm_short_of_its_trials_is_incomplete(self):
        line = self.arm({"c1": [1.0, 1.0], "c2": [1.0]}, "c1 c2")
        self.assertIs(line["incomplete"], True)
        self.assertNotIn("missing", line)

    def test_arm_missing_an_expected_case_is_incomplete_and_names_it(self):
        line = self.arm({"c1": [1.0, 1.0]}, "c1 c2")
        self.assertIs(line["incomplete"], True)
        self.assertEqual(line["missing"], ["c2"])

    def test_experiment_record_without_its_expected_cases_is_refused(self):
        r = self.py("record", "--skill", "demo", "--tree", "abc123", "--runs", "2", "--ablation", "none",
                    "--out", str(self.hist), "--experiment", "0001", "--arm", "a", "--experiment-run", "x",
                    self.result({"c1": [1.0, 1.0]}))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertFalse(self.hist.exists())

    def test_first_record_blinded_with_no_earlier_run_is_not_called_a_new_baseline(self):
        self.record({"c1": [1.0]}, "--blinded")
        r = self.py("trend", "demo")
        self.assertNotIn("new baseline", r.stdout)

    def test_unblinded_run_after_blinded_ones_compares_with_the_last_unblinded(self):
        self.record({"c1": [1.0]}, date="2026-12-01T00:00:00Z")
        self.record({"c1": [0.5]}, "--blinded", date="2026-12-10T00:00:00Z")
        self.record({"c1": [0.9]}, date="2026-12-20T00:00:00Z")
        r = self.py("trend", "demo")
        row = next(l for l in r.stdout.splitlines() if "2026-12-20" in l)
        self.assertIn("-0.10", row)

    def test_trend_shows_a_run_with_no_scored_case_as_n_a(self):
        self.record({"c1": [1.0]}, "--blinded", date="2026-12-20T00:00:00Z")
        f = Path(self.repo) / "err.json"
        f.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-24T00:00:00Z", "cases": [
            {"name": "c1", "arms": {"with": [{"score": 0, "error": "runner failed"}]}}]}))
        self.py("record", "--skill", "demo", "--tree", "abc123", "--runs", "1", "--ablation", "none",
                "--out", str(self.hist), "--blinded", str(f))
        r = self.py("trend", "demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        row = next(l for l in r.stdout.splitlines() if "2026-12-24" in l)
        self.assertIn("n/a", row)

    def test_trend_lists_experiment_arms_apart(self):
        self.record({"c1": [1.0]}, "--blinded", date="2026-12-20T00:00:00Z")
        self.arm({"c1": [0.0, 0.0]}, "c1")
        r = self.py("trend", "demo")
        row = next(l for l in r.stdout.splitlines() if "2026-12-24" in l)
        self.assertIn("experiment 0001 arm minimal", row)
        self.assertNotIn("-1.00", r.stdout)


if __name__ == "__main__":
    unittest.main()
