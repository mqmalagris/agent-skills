#!/usr/bin/env python3
"""Integration tests for the one retry a failed eval case gets (plan 0039, roadmap item 26 change 2).

eval-run.sh gives a case that isn't a boundary case in force one retry, in the same call, when
exactly one of its runs failed or every run errored; eval_history.py passes a retried case when
the retry scored at least 0.8, keeps `with` as the mean of every run that didn't error, and warns
when a case was retried on the skill's previous non-experiment line too. Each test builds a
throwaway repo with one skill and runs eval-run.sh with a fake `claude`. Test names carry AC ids.

POSIX only, like the other eval-run tests (the fake is a shell-run script):
  python3 -m unittest discover -s scripts/tests -v
"""
import json, os, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

# FAKE_SPEC: {"<case>": {"with": [score|"E", ...], "without": [...], "base": [...], "retry": [...]}}; the
# "retry" list is read when the --json path is under retry/, "base" under base/. A case not named, or a run
# past its list, scores 1.0. "suite_runs": N writes only N runs on the suite call and exits 1 (the runner
# stopped early); "no_json": [kind, ...] writes no result on those calls and exits 1. Each call appends one
# JSON line to FAKE_CALLS.
FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, sys, tempfile
from pathlib import Path
args = sys.argv[1:]
prompt = Path(args[2])
case = prompt.parent.name
out = Path(args[args.index("--json") + 1])
runs = int(args[args.index("--runs") + 1])
ablation = args[args.index("--ablation") + 1]
spec = json.loads(os.environ.get("FAKE_SPEC", "{}")).get(case, {})
kind = "retry" if "/retry/" in str(out) else "base" if "/base/" in str(out) else "suite"
with open(os.environ["FAKE_CALLS"], "a") as fh:
    fh.write(json.dumps({"case": case, "kind": kind, "runs": runs, "ablation": ablation, "out": str(out)}) + "\n")

# Like a real trace, the run calls the Skill tool for the skill under test (the staged copy's plugin
# is named after it); "noskill" leaves the call out (ledger item 0025).
skill_call = {} if spec.get("mode") == "noskill" else {"type": "assistant", "message": {"content": [
    {"type": "tool_use", "id": "toolu_fake", "name": "Skill", "input": {"skill": prompt.parents[2].name + ":" + prompt.parents[2].name}},
    {"type": "tool_result", "tool_use_id": "toolu_fake", "content": "Launching skill"}]}}

def one_run(arm, i):
    d = tempfile.mkdtemp(prefix="claude-eval-")
    (Path(d) / "out").mkdir()
    trace = Path(d) / "out" / "trace.jsonl"
    trace.write_text(json.dumps({"case": case, "arm": arm, "run": i, "kind": kind, **skill_call}) + "\n")
    key = arm if arm == "without" else {"retry": "retry", "base": "base"}.get(kind, "with")
    scores = spec.get(key, [])
    s = scores[i] if i < len(scores) else 1.0
    err = "boom" if s == "E" else None
    score = 0.0 if err else float(s)
    return {"score": score, "passed": score >= 0.8 and not err, "error": err, "tracePath": str(trace)}

if kind in spec.get("no_json", []):
    sys.exit(1)
short = kind == "suite" and "suite_runs" in spec
if short:
    runs = spec["suite_runs"]
arms = {"with": [one_run("with", i) for i in range(runs)]}
if ablation == "with-without":
    arms["without"] = [one_run("without", i) for i in range(runs)]
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-30T00:00:00Z",
    "cases": [{"name": case, "arms": arms}]}))
sys.exit(0 if not short and all(r["score"] >= 0.8 and not r["error"] for r in arms["with"]) else 1)
'''

PREREG = """\
skill: demo
control: full
negative_control: minimal
variants:
  minimal: experiments/0001-demo-prose/minimal.md
trials: 2
floor: 0.15
promote_if: gap >= 0.15
"""

WARNING = "retried on 2 lines in a row: steady this case"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


def history_line(cases, **extra):
    """A recorded line for skill demo, as record writes one, with the given per-case fields."""
    return {"date": "2026-12-29T00:00:00Z", "skill": "demo", "version": "1.0.0", "tree": "0" * 40,
            "claude": "fake", "platform": "linux", "runs": 1, "ablation": "none",
            "cases": {k: {"with": 1.0, "without": None, "runs": 1, "failed_runs": 0, **v} for k, v in cases.items()},
            "skipped": [], "mean_with": 1.0, "mean_delta": None, "passed": True, "blinded": True, **extra}


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRetry(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("retry-")
        self.bin = tempfile.mkdtemp(prefix="fake-claude-")
        self.tmp = tempfile.mkdtemp(prefix="evaltmp-")
        fake = Path(self.bin) / "claude"
        fake.write_text(FAKE_CLAUDE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.calls_file = Path(self.bin) / "calls"
        self.calls_file.write_text("")
        (Path(self.repo) / "scripts").mkdir()
        for f in ("eval-run.sh", "eval_history.py", "validate_repo.py"):
            shutil.copy(SCRIPTS / f, Path(self.repo) / "scripts")
        write(self.repo, ".gitignore", "skills/*/evals/results/\n")
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(self.repo, "skills/demo/SKILL.md", "---\nname: demo\n---\nFULL TEXT\n")
        write(self.repo, "skills/demo/evals/case-a/prompt.md", "---\ntags: [demo]\n---\nDo it.\n")
        write(self.repo, "skills/demo/evals/case-b/prompt.md", "---\ntags: [demo]\n---\nAnother.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()

    def tearDown(self):
        for d in (self.repo, self.bin, self.tmp):
            shutil.rmtree(d, ignore_errors=True)

    def run_eval(self, *args, spec=None):
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
               "FAKE_CALLS": str(self.calls_file), "FAKE_SPEC": json.dumps(spec or {}),
               "TMPDIR": self.tmp, "EVAL_PAR": "1"}
        return subprocess.run(["bash", "scripts/eval-run.sh", *args], cwd=self.repo,
                              capture_output=True, text=True, env=env)

    def py(self, *args):
        return subprocess.run([sys.executable, "scripts/eval_history.py", *args], cwd=self.repo,
                              capture_output=True, text=True)

    def calls(self, case=None, kind=None):
        rows = [json.loads(l) for l in self.calls_file.read_text().splitlines() if l.strip()]
        return [r for r in rows if (case is None or r["case"] == case) and (kind is None or r["kind"] == kind)]

    def out_dir(self):
        runs = sorted((Path(self.repo) / "skills/demo/evals/results").glob("_run-*"))
        self.assertEqual(len(runs), 1, runs)
        return runs[0]

    def history(self):
        f = Path(self.repo) / "evals-history" / "demo.jsonl"
        return [json.loads(l) for l in f.read_text().splitlines() if l.strip()]

    def seed_history(self, *lines):
        f = Path(self.repo) / "evals-history" / "demo.jsonl"
        f.parent.mkdir(exist_ok=True)
        f.write_text("".join(json.dumps(l) + "\n" for l in lines))

    def say(self, r):
        return r.stdout + r.stderr

    # AC-99: who gets the retry

    def test_ac_99a_failed_case_runs_once_more_and_passing_case_does_not(self):
        r = self.run_eval("demo", spec={"case-a": {"with": [0.667], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual(len(self.calls("case-a", "retry")), 1)
        self.assertEqual(self.calls("case-a", "retry")[0]["runs"], 1)
        self.assertEqual(self.calls("case-b", "retry"), [])
        self.assertTrue((self.out_dir() / "retry" / "case-a.json").is_file())
        self.assertFalse((self.out_dir() / "retry" / "case-b.json").exists())

    def test_ac_99b_case_whose_only_run_errored_runs_once_more(self):
        r = self.run_eval("demo", spec={"case-a": {"with": ["E"], "retry": [1.0]}})
        self.assertEqual(len(self.calls("case-a", "retry")), 1, self.say(r))
        self.assertEqual(r.returncode, 0, self.say(r))

    def test_ac_99c_boundary_case_in_force_is_not_retried(self):
        write(self.repo, "skills/demo/evals/case-a/prompt.md", "---\ntags: [demo, boundary:AC-1]\n---\nDo it.\n")
        r = self.run_eval("demo", spec={"case-a": {"with": [1.0, 0.5, 1.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])
        self.assertEqual([c["runs"] for c in self.calls("case-a", "suite")], [3])

    def test_ac_99d_base_check_runs_a_case_once_with_no_retry(self):
        write(self.repo, "skills/demo/evals/case-a/prompt.md", "---\ntags: [demo]\n---\nDo it, changed.\n")
        r = self.run_eval("demo", "--base", self.base, spec={"case-a": {"base": [1.0], "retry": [1.0]}})
        self.assertEqual(len(self.calls("case-a", "base")), 1, self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])

    def test_ac_99e_experiment_arm_case_runs_its_trials_and_no_more(self):
        write(self.repo, "experiments/0001-demo-prose.yaml", PREREG)
        write(self.repo, "experiments/0001-demo-prose/minimal.md", "---\nname: demo\n---\nMINIMAL TEXT\n")
        r = self.run_eval("demo", "--experiment", "0001", spec={"case-a": {"with": [0.0, 0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual([c["runs"] for c in self.calls("case-a")], [2, 2])   # one call per arm
        self.assertEqual(self.calls(kind="retry"), [])

    def test_ac_99f_two_failed_runs_get_no_retry(self):
        r = self.run_eval("demo", "--runs", "3", spec={"case-a": {"with": [1.0, 0.0, 0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])

    # AC-100: when a retried case passes

    def test_ac_100a_e2e_retry_rescues_one_miss_and_the_line_says_so(self):
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": [0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        line = self.history()[-1]
        self.assertTrue(line["passed"], line)
        a = line["cases"]["case-a"]
        self.assertEqual((a["with"], a["runs"], a["failed_runs"], a.get("retried"), a.get("retry_score")),
                         (0.5, 2, 1, True, 1.0), a)
        self.assertNotIn("retried", line["cases"]["case-b"])

    def test_ac_100b_three_runs_one_miss_retry_passes_with_mean_075(self):
        r = self.run_eval("demo", "--record", "--runs", "3",
                          spec={"case-a": {"with": [1.0, 1.0, 0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        line = self.history()[-1]
        self.assertTrue(line["passed"], line)
        self.assertEqual(line["cases"]["case-a"]["with"], 0.75)

    def test_ac_100c_retry_below_threshold_fails_the_line(self):
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": [0.0], "retry": [0.667]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        self.assertFalse(self.history()[-1]["passed"])

    def test_ac_100d_errored_run_and_errored_retry_leave_no_mean_and_fail(self):
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": ["E"], "retry": ["E"]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        line = self.history()[-1]
        self.assertIsNone(line["cases"]["case-a"]["with"])
        self.assertFalse(line["passed"])

    def test_ac_100e_run_without_record_exits_0_on_a_passing_retry(self):
        r = self.run_eval("demo", spec={"case-a": {"with": [0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertFalse((Path(self.repo) / "evals-history" / "demo.jsonl").exists())

    # AC-101: the repeat retry warning

    def test_ac_101a_retried_on_two_lines_in_a_row_warns_and_still_passes(self):
        self.seed_history(history_line({"case-a": {"with": 0.5, "runs": 2, "failed_runs": 1,
                                                    "retried": True, "retry_score": 1.0}}))
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": [0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertIn(f"case-a: {WARNING}", self.say(r))
        self.assertTrue(self.history()[-1]["passed"])
        t = self.py("trend", "demo")
        self.assertEqual(t.returncode, 0, self.say(t))
        last = [l for l in t.stdout.splitlines() if l.strip()][-1]
        self.assertIn(f"case-a: {WARNING}", last)

    def test_ac_101b_an_experiment_line_in_between_is_skipped_over(self):
        self.seed_history(history_line({"case-a": {}}),
                          history_line({"case-a": {"retried": True, "retry_score": 1.0}},
                                       experiment="0001", arm="full", experiment_run="x"))
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": [0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertNotIn(WARNING, self.say(r))
        t = self.py("trend", "demo")
        self.assertEqual(t.returncode, 0, self.say(t))
        self.assertNotIn(WARNING, t.stdout)

    def test_ac_99_case_passing_on_its_mean_with_one_low_run_gets_no_retry(self):
        # 1.0, 1.0, 0.5 is a mean of 0.833, a pass: a retry could only pull it down (0.0 would make it 0.625).
        r = self.run_eval("demo", "--record", "--runs", "3",
                          spec={"case-a": {"with": [1.0, 1.0, 0.5], "retry": [0.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])
        line = self.history()[-1]
        self.assertTrue(line["passed"], line)
        self.assertNotIn("retried", line["cases"]["case-a"])

    def test_ac_99_one_failed_and_one_errored_run_get_the_retry_and_pass_on_it(self):
        r = self.run_eval("demo", "--record", "--runs", "2", spec={"case-a": {"with": [0.0, "E"], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual(len(self.calls("case-a", "retry")), 1)
        a = self.history()[-1]["cases"]["case-a"]
        self.assertEqual((a["with"], a["failed_runs"], a.get("errors"), a.get("retry_score")), (0.5, 1, 1, 1.0), a)
        self.assertTrue(self.history()[-1]["passed"])

    def test_ac_99_three_errored_runs_get_the_retry_and_pass_on_it(self):
        r = self.run_eval("demo", "--runs", "3", spec={"case-a": {"with": ["E", "E", "E"], "retry": [1.0]}})
        self.assertEqual(len(self.calls("case-a", "retry")), 1, self.say(r))
        self.assertEqual(r.returncode, 0, self.say(r))

    def test_ac_100_retry_scoring_exactly_the_threshold_passes(self):
        r = self.run_eval("demo", spec={"case-a": {"with": [0.0], "retry": [0.8]}})
        self.assertEqual(r.returncode, 0, self.say(r))

    def test_all_passing_run_makes_no_retry_folder_and_marks_no_case_retried(self):
        r = self.run_eval("demo", "--record")
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual(self.calls(kind="retry"), [])
        self.assertFalse((self.out_dir() / "retry").exists())
        self.assertFalse(any("retried" in c for c in self.history()[-1]["cases"].values()))

    def test_case_short_of_its_runs_fails_and_gets_no_retry(self):
        # --runs 3, but the runner wrote one passing run and stopped: what didn't run never passes.
        r = self.run_eval("demo", "--record", "--runs", "3", spec={"case-a": {"suite_runs": 1, "retry": [1.0]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        self.assertIn("short    case-a", self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])
        self.assertFalse(self.history()[-1]["passed"])

    def test_case_with_no_result_fails_as_not_run(self):
        r = self.run_eval("demo", spec={"case-a": {"no_json": ["suite"]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        self.assertIn("not run  case-a", self.say(r))
        self.assertEqual(self.calls("case-a", "retry"), [])

    def test_retry_that_writes_no_result_fails_the_case(self):
        r = self.run_eval("demo", spec={"case-a": {"with": [0.0], "no_json": ["retry"]}})
        self.assertEqual(len(self.calls("case-a", "retry")), 1, self.say(r))
        self.assertEqual(r.returncode, 1, self.say(r))

    # AC-102: traces

    def test_ac_102a_failed_retry_keeps_its_trace(self):
        r = self.run_eval("demo", spec={"case-a": {"with": [0.0], "retry": [0.0]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        out = self.out_dir()
        self.assertTrue((out / "case-a.with-run1.trace.jsonl").is_file())
        self.assertTrue((out / "retry" / "case-a.with-run1.trace.jsonl").is_file())
        self.assertEqual(json.loads((out / "retry" / "case-a.with-run1.trace.jsonl").read_text())["kind"], "retry")

    # Edge cases (plan 0039)

    def test_retry_that_errors_after_a_failed_run_fails_the_case(self):
        r = self.run_eval("demo", "--record", spec={"case-a": {"with": [0.0], "retry": ["E"]}})
        self.assertEqual(r.returncode, 1, self.say(r))
        a = self.history()[-1]["cases"]["case-a"]
        self.assertEqual((a["with"], a["failed_runs"], a.get("errors"), a.get("retried")), (0.0, 1, 1, True), a)
        self.assertFalse(self.history()[-1]["passed"])

    def test_boundary_case_on_unchanged_skill_text_is_an_ordinary_case_and_gets_the_retry(self):
        write(self.repo, "skills/demo/evals/case-a/prompt.md", "---\ntags: [demo, boundary:AC-1]\n---\nDo it.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "tag")
        head = git(self.repo, "rev-parse", "HEAD").strip()
        r = self.run_eval("demo", "--base", head, spec={"case-a": {"with": [0.0], "retry": [1.0]}})
        self.assertEqual(len(self.calls("case-a", "retry")), 1, self.say(r))
        self.assertEqual(r.returncode, 0, self.say(r))

    def test_retry_under_baseline_runs_only_the_with_arm(self):
        r = self.run_eval("demo", "--record", "--baseline",
                          spec={"case-a": {"with": [0.0], "without": [0.0], "retry": [1.0]}})
        self.assertEqual(r.returncode, 0, self.say(r))
        self.assertEqual([c["ablation"] for c in self.calls("case-a", "retry")], ["none"])
        a = self.history()[-1]["cases"]["case-a"]
        self.assertEqual((a["with"], a["without"]), (0.5, 0.0), a)

    def test_merged_recheck_files_are_ordinary_runs_not_a_retry(self):
        d = Path(self.bin)
        for i, s in enumerate((0.0, 1.0)):
            (d / f"r{i}.json").write_text(json.dumps({"claudeVersion": "fake", "cases": [
                {"name": "case-a", "arms": {"with": [{"score": s, "error": None}]}}]}))
        out = d / "h.jsonl"
        r = self.py("record", "--skill", "demo", "--tree", "t", "--runs", "1", "--ablation", "none",
                    "--out", str(out), str(d / "r0.json"), str(d / "r1.json"))
        self.assertEqual(r.returncode, 0, self.say(r))
        line = json.loads(out.read_text().splitlines()[-1])
        self.assertNotIn("retried", line["cases"]["case-a"])
        self.assertEqual(line["cases"]["case-a"]["with"], 0.5)
        self.assertFalse(line["passed"])


if __name__ == "__main__":
    unittest.main()
