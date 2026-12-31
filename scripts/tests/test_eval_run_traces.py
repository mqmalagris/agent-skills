#!/usr/bin/env python3
"""Integration tests for kept traces in eval-run.sh (plan 0037, roadmap item 26 change 1).

A run that scored below 0.8, or errored, leaves its trace next to its case's JSON as
`<case>.<arm>-run<N>.trace.jsonl`; a passing run leaves none; and no temp folder the runner
kept survives eval-run. Each test builds a throwaway repo with one skill, copies the scripts in
and runs eval-run.sh with a fake `claude` that, like the real runner, makes a
`claude-eval-*` folder under TMPDIR per run with the trace and a read-only scaffold in it, and
deletes it unless given --keep-temp. Test names carry AC ids.

POSIX only, like the other eval-run tests (the fake is a shell-run script):
  python3 -m unittest discover -s scripts/tests -v
"""
import json, os, shutil, signal, stat, subprocess, sys, tempfile, time, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

# FAKE_SPEC: {"<case>": {"with": [score|"E", ...], "without": [...], "base": [...],
#             "mode": "crash" | "notrace" | "ignore-tmpdir" | "temp-env" | "hang"}}; a case not named scores
# 1.0 on every run. "temp-env" takes its folder from TEMP, as the runner does on native Windows.
FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, shutil, sys, tempfile
from pathlib import Path
args = sys.argv[1:]
prompt = Path(args[2])
case = prompt.parent.name
out = Path(args[args.index("--json") + 1])
runs = int(args[args.index("--runs") + 1])
ablation = args[args.index("--ablation") + 1]
keep = "--keep-temp" in args
spec = json.loads(os.environ.get("FAKE_SPEC", "{}")).get(case, {})
mode = spec.get("mode")
base = "/base/" in str(out)
where = {"ignore-tmpdir": os.environ["FAKE_ALT_TMP"], "temp-env": os.environ.get("TEMP")}.get(mode) or tempfile.gettempdir()

def drop(d):
    for p, dirs, _ in os.walk(d):
        for x in dirs:
            os.chmod(os.path.join(p, x), 0o700)
    shutil.rmtree(d)

# Like a real trace, the run calls the Skill tool for the skill under test (the staged copy's plugin
# is named after it); "noskill" leaves the call out (ledger item 0025).
skill_call = {} if spec.get("mode") == "noskill" else {"type": "assistant", "message": {"content": [
    {"type": "tool_use", "id": "toolu_fake", "name": "Skill", "input": {"skill": prompt.parents[2].name + ":" + prompt.parents[2].name}},
    {"type": "tool_result", "tool_use_id": "toolu_fake", "content": "Launching skill"}]}}

def one_run(arm, i):
    d = tempfile.mkdtemp(prefix="claude-eval-", dir=where)
    with open(os.environ["FAKE_LOG"], "a") as fh:
        fh.write(d + "\n")
    (Path(d) / "out").mkdir()
    trace = Path(d) / "out" / "trace.jsonl"
    trace.write_text(json.dumps({"case": case, "arm": arm, "run": i, "base": base, **skill_call}) + "\n")
    scaffold = Path(d) / "scaffold"
    scaffold.mkdir()
    (scaffold / "repo.txt").write_text("x")
    scaffold.chmod(0o500)
    if mode == "crash":
        sys.exit(1)
    if mode == "hang":
        import time
        time.sleep(60)
    scores = spec.get("base" if base else arm, [])
    s = scores[i] if i < len(scores) else 1.0
    err = "boom" if s == "E" else None
    score = 0.0 if err else float(s)
    path = str(Path(d) / "gone" / "trace.jsonl") if mode == "notrace" else str(trace)
    if not keep:
        drop(d)
    return {"score": score, "passed": score >= 0.8 and not err, "error": err, "tracePath": path}

arms = {"with": [one_run("with", i) for i in range(runs)]}
if ablation == "with-without":
    arms["without"] = [one_run("without", i) for i in range(runs)]
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-28T00:00:00Z",
    "cases": [{"name": case, "arms": arms}]}))
ok = all(r["score"] >= 0.8 and not r["error"] for r in arms["with"])
sys.exit(0 if ok else 1)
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunTraces(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("traces-")
        self.bin = tempfile.mkdtemp(prefix="fake-claude-")
        self.tmp = tempfile.mkdtemp(prefix="evaltmp-")      # eval-run's own TMPDIR
        self.alt = tempfile.mkdtemp(prefix="alttmp-")       # where a runner ignoring TMPDIR goes
        fake = Path(self.bin) / "claude"
        fake.write_text(FAKE_CLAUDE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.log = Path(self.bin) / "log"
        self.log.write_text("")
        (Path(self.repo) / "scripts").mkdir()
        for f in ("eval-run.sh", "eval_history.py", "validate_repo.py"):
            shutil.copy(SCRIPTS / f, Path(self.repo) / "scripts")
        write(self.repo, ".gitignore", "skills/*/evals/results/\n")
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(self.repo, "skills/demo/SKILL.md", "---\nname: demo\n---\nFULL TEXT\n")
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo]\n---\nDo it.\n")
        write(self.repo, "skills/demo/evals/c2/prompt.md", "---\ntags: [demo]\n---\nAnother.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()

    def tearDown(self):
        for d in (self.repo, self.bin, self.tmp, self.alt):
            for p, dirs, _ in os.walk(d):
                for x in dirs:
                    try:
                        os.chmod(os.path.join(p, x), 0o700)
                    except OSError:
                        pass
            shutil.rmtree(d, ignore_errors=True)

    def env(self, spec, par):
        return {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
                "FAKE_LOG": str(self.log), "FAKE_SPEC": json.dumps(spec or {}),
                "FAKE_ALT_TMP": self.alt, "TMPDIR": self.tmp, "EVAL_PAR": par}

    def run_eval(self, *args, spec=None, par="1", extra_env=None):
        return subprocess.run(["bash", "scripts/eval-run.sh", *args], cwd=self.repo,
                              capture_output=True, text=True, env={**self.env(spec, par), **(extra_env or {})})

    def keep_traces(self, result_obj, dest):
        """eval_history.py keep-traces on its own, on a result written as given (raw text when a str)."""
        res = Path(self.bin) / "result.json"
        res.write_text(result_obj if isinstance(result_obj, str) else json.dumps(result_obj))
        return subprocess.run([sys.executable, "scripts/eval_history.py", "keep-traces", "--result", str(res),
                               "--dest", str(dest)], cwd=self.repo, capture_output=True, text=True)

    def holder(self, name, runs=1, prefix="claude-eval-"):
        """A runner-kept folder under self.alt: <prefix><name>/run-N/out/trace.jsonl for each run (one level
        deeper than the runner's own layout, so the holder is found by name, not by depth)."""
        h = Path(self.alt) / f"{prefix}{name}"
        for n in range(1, runs + 1):
            (h / f"run-{n}" / "out").mkdir(parents=True)
            (h / f"run-{n}" / "out" / "trace.jsonl").write_text(f'{{"run": {n}}}\n')
        return h

    @staticmethod
    def result(runs):
        return {"cases": [{"name": "c1", "arms": {"with": runs}}]}

    def out_dir(self):
        runs = sorted((Path(self.repo) / "skills/demo/evals/results").glob("_run-*"))
        self.assertEqual(len(runs), 1, runs)
        return runs[0]

    def traces(self, d=None):
        d = d or self.out_dir()
        return sorted(p.name for p in d.glob("*.trace.jsonl"))

    def runner_folders(self):
        return [l for l in self.log.read_text().splitlines() if l.strip()]

    def assert_no_folder_left(self):
        left = [d for d in self.runner_folders() if os.path.exists(d)]
        self.assertEqual(left, [], "runner folders left behind")
        self.assertEqual(os.listdir(self.tmp), [], "eval-run's TMPDIR not empty")
        self.assertEqual(os.listdir(self.alt), [], "folder outside TMPDIR left behind")

    def test_ac_95a_failed_run_keeps_its_trace_and_passing_run_none(self):
        r = self.run_eval("demo", "--runs", "2", spec={"c1": {"with": [1.0, 0.5]}})
        # One failed run of two gets one retry (plan 0039), which this fake scores 1.0: the case passes.
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.with-run2.trace.jsonl"])
        kept = json.loads((self.out_dir() / "c1.with-run2.trace.jsonl").read_text())
        self.assertEqual((kept["case"], kept["arm"], kept["run"]), ("c1", "with", 1))

    def test_ac_95b_errored_run_keeps_its_trace(self):
        r = self.run_eval("demo", spec={"c1": {"with": ["E"]}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.with-run1.trace.jsonl"])

    def test_ac_95c_all_passing_runs_keep_nothing(self):
        r = self.run_eval("demo", "--runs", "3")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.traces(), [])

    def test_run_at_exactly_the_threshold_passes_and_keeps_nothing(self):
        r = self.run_eval("demo", spec={"c1": {"with": [0.8]}})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.traces(), [])

    def test_ac_95d_baseline_without_arm_keeps_under_its_arm_name(self):
        r = self.run_eval("demo", "--baseline", spec={"c1": {"with": [1.0], "without": [0.0]}})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.without-run1.trace.jsonl"])

    def test_ac_96a_no_folder_survives_passing_or_failing_runs(self):
        r = self.run_eval("demo", spec={"c1": {"with": [0.0]}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(len(self.runner_folders()), 3)   # c1, its one retry (plan 0039), c2
        self.assertEqual(self.traces(), ["c1.with-run1.trace.jsonl"])   # the passing c2 keeps none
        self.assert_no_folder_left()

    def test_ac_96b_runner_crash_fails_the_case_and_leaves_no_folder(self):
        r = self.run_eval("demo", spec={"c1": {"mode": "crash"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"FAIL\s+c1")
        self.assertEqual(self.traces(), [])
        self.assert_no_folder_left()

    def test_runner_ignoring_tmpdir_still_leaves_no_folder(self):
        r = self.run_eval("demo", spec={"c1": {"mode": "ignore-tmpdir", "with": [0.0]}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.with-run1.trace.jsonl"])
        self.assert_no_folder_left()

    def test_parallel_cases_each_keep_their_own_trace(self):
        r = self.run_eval("demo", spec={"c1": {"with": [0.0]}, "c2": {"with": [0.5]}}, par="2")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.with-run1.trace.jsonl", "c2.with-run1.trace.jsonl"])
        self.assertEqual(json.loads((self.out_dir() / "c2.with-run1.trace.jsonl").read_text())["case"], "c2")
        self.assert_no_folder_left()

    def test_interrupted_run_leaves_no_folder(self):
        env = self.env({"c1": {"mode": "hang"}, "c2": {"mode": "hang"}}, "1")
        proc = subprocess.Popen(["bash", "scripts/eval-run.sh", "demo"], cwd=self.repo, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            deadline = time.time() + 20
            while not self.runner_folders() and time.time() < deadline:
                time.sleep(0.1)
            self.assertTrue(self.runner_folders(), "the fake runner never started")
            os.killpg(proc.pid, signal.SIGINT)   # Ctrl-C reaches the whole process group
            proc.wait(timeout=20)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        self.assert_no_folder_left()

    def test_runner_reading_temp_like_native_windows_leaves_no_folder(self):
        r = self.run_eval("demo", spec={"c1": {"mode": "temp-env", "with": [0.0]}}, extra_env={"TEMP": self.alt})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.traces(), ["c1.with-run1.trace.jsonl"])
        self.assert_no_folder_left()

    def test_runs_sharing_one_holder_each_keep_their_trace(self):
        h = self.holder("shared", runs=2)
        dest = Path(self.bin) / "dest"
        dest.mkdir()
        r = self.keep_traces(self.result([
            {"score": 0.5, "error": None, "tracePath": str(h / "run-1" / "out" / "trace.jsonl")},
            {"score": 0.5, "error": None, "tracePath": str(h / "run-2" / "out" / "trace.jsonl")}]), dest)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(p.name for p in dest.iterdir()), ["c1.with-run1.trace.jsonl", "c1.with-run2.trace.jsonl"])
        self.assertEqual(json.loads((dest / "c1.with-run2.trace.jsonl").read_text())["run"], 2)
        self.assertFalse(h.exists())

    def test_folder_not_named_like_the_runners_is_never_removed(self):
        h = self.holder("mine", prefix="keepme-")
        r = self.keep_traces(self.result([{"score": 0.0, "error": None, "tracePath": str(h / "run-1" / "out" / "trace.jsonl")}]),
                             self.bin)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((h / "run-1" / "out" / "trace.jsonl").is_file())

    def test_removal_never_follows_a_symlink_out_of_the_folder(self):
        outside = Path(tempfile.mkdtemp(prefix="outside-"))
        self.addCleanup(shutil.rmtree, outside, True)
        (outside / "keep.txt").write_text("x")
        outside.chmod(0o755)
        h = self.holder("linked")
        (h / "run-1" / "link").symlink_to(outside, target_is_directory=True)
        (h / "run-1").chmod(0o500)
        r = self.keep_traces(self.result([{"score": 1.0, "error": None, "tracePath": str(h / "run-1" / "out" / "trace.jsonl")}]),
                             self.bin)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(h.exists())
        self.assertEqual(stat.S_IMODE(outside.stat().st_mode), 0o755)
        self.assertTrue((outside / "keep.txt").is_file())

    def test_unreadable_or_odd_results_keep_what_they_can_and_exit_0(self):
        h = self.holder("odd", runs=2)
        dest = Path(self.bin) / "dest"
        dest.mkdir()
        for bad in ("not json", "[1, 2]", "null", json.dumps({"cases": [{"name": "c1", "arms": None}]})):
            r = self.keep_traces(bad, dest)
            self.assertEqual((r.returncode, r.stderr), (0, ""), bad)
        # A run with no score counts as failed, and one bad run doesn't stop the next one's trace.
        r = self.keep_traces(self.result([
            {"score": None, "error": None, "tracePath": None},
            {"score": 0.1, "error": None, "tracePath": str(h / "run-2" / "out" / "trace.jsonl")}]), dest)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertIn("with run 1 has no trace", r.stdout)
        self.assertEqual(sorted(p.name for p in dest.iterdir()), ["c1.with-run2.trace.jsonl"])

    def test_ac_97a_boundary_repeat_keeps_the_failed_runs_trace(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, boundary:AC-1]\n---\nDo it.\n")
        r = self.run_eval("demo", spec={"c1": {"with": [1.0, 0.5, 1.0]}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"boundary\s+c1 \(AC-1\): 1 of 3 run\(s\) failed")
        self.assertEqual(self.traces(), ["c1.with-run2.trace.jsonl"])
        self.assert_no_folder_left()

    def test_ac_97b_base_check_keeps_its_trace_in_base_folder(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo]\n---\nDo it, changed.\n")
        r = self.run_eval("demo", "--base", self.base, spec={"c1": {"base": [0.0]}})
        out = self.out_dir()
        self.assertEqual(self.traces(out), [], r.stdout + r.stderr)
        self.assertEqual(self.traces(out / "base"), ["c1.with-run1.trace.jsonl"])
        self.assertTrue(json.loads((out / "base" / "c1.with-run1.trace.jsonl").read_text())["base"])
        self.assert_no_folder_left()

    def test_experiment_arm_keeps_its_trace_in_the_arm_folder(self):
        write(self.repo, "experiments/0001-demo-prose.yaml", PREREG)
        write(self.repo, "experiments/0001-demo-prose/minimal.md", "---\nname: demo\n---\nMINIMAL TEXT\n")
        r = self.run_eval("demo", "--experiment", "0001", spec={"c1": {"with": [0.0]}})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = self.out_dir()
        for arm in ("full", "minimal"):
            self.assertEqual(self.traces(out / arm), ["c1.with-run1.trace.jsonl"], arm)
        self.assert_no_folder_left()

    def test_ac_98a_missing_trace_is_named_in_the_log(self):
        r = self.run_eval("demo", spec={"c1": {"mode": "notrace", "with": [0.0]}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"FAIL\s+c1")
        self.assertEqual(self.traces(), [])
        self.assertIn("run 1 has no trace", (self.out_dir() / "c1.log").read_text())
        self.assert_no_folder_left()


if __name__ == "__main__":
    unittest.main()
