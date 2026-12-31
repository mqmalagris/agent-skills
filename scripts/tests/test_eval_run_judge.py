#!/usr/bin/env python3
"""Integration tests for a case's own judge model in eval-run.sh (plan 0036).

A case tagged `judge:<alias>` in its prompt.md `tags:` is graded by that model:
eval-run.sh passes `--judge-model <alias>` on every call for that case (the suite,
boundary repeats, the base check, experiment arms), and the record says which judge
graded it. Each test builds a throwaway repo with one skill, copies the scripts in
and runs eval-run.sh with a fake `claude` that logs its arguments. Test names carry
AC ids.

POSIX only, like the other eval-run tests (the fake is a shell-run script):
  python3 -m unittest discover -s scripts/tests -v
"""
import json, os, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
prompt = Path(args[2])
out = Path(args[args.index("--json") + 1])
runs = int(args[args.index("--runs") + 1])
judge = args[args.index("--judge-model") + 1] if "--judge-model" in args else None
skill_md = (prompt.parent.parent.parent / "SKILL.md").read_text()
with open(os.environ["FAKE_LOG"], "a") as fh:
    fh.write(json.dumps({"case": prompt.parent.name, "judge": judge, "runs": runs,
                         "ablation": args[args.index("--ablation") + 1],
                         "judge_flags": args.count("--judge-model"), "skill": skill_md.splitlines()[-1],
                         "base": "/base/" in str(out)}) + "\n")
# Like the real runner, each run leaves a trace in a claude-eval-* folder, and it calls the Skill tool for
# the skill under test (ledger item 0025: a run with no readable trace, or no such call, scores 0).
def trace_path():
    import tempfile
    d = Path(tempfile.mkdtemp(prefix="claude-eval-"))
    (d / "out").mkdir()
    s = prompt.parents[2].name
    (d / "out" / "trace.jsonl").write_text(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "toolu_fake", "name": "Skill", "input": {"skill": s + ":" + s}},
        {"type": "tool_result", "tool_use_id": "toolu_fake", "content": "Launching skill"}]}}) + "\n")
    return str(d / "out" / "trace.jsonl")
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-28T00:00:00Z",
    "cases": [{"name": prompt.parent.name, "arms": {"with": [{"score": float(os.environ.get("FAKE_SCORE", "1.0")),
                                                         "tracePath": trace_path()}] * runs}}]}))
sys.exit(0 if float(os.environ.get("FAKE_SCORE", "1.0")) >= 0.8 else 1)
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
class EvalRunJudge(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("judge-")
        self.bin = tempfile.mkdtemp(prefix="fake-claude-")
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
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, judge:sonnet]\n---\nDo it.\n")
        write(self.repo, "skills/demo/evals/c2/prompt.md", "---\ntags: [demo]\n---\nAnother.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.bin, ignore_errors=True)

    def run_eval(self, *args):
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
               "FAKE_LOG": str(self.log), "EVAL_PAR": "1"}
        return subprocess.run(["bash", "scripts/eval-run.sh", *args], cwd=self.repo,
                              capture_output=True, text=True, env=env)

    def calls(self):
        return [json.loads(l) for l in self.log.read_text().splitlines() if l.strip()]

    def history(self):
        f = Path(self.repo) / "evals-history" / "demo.jsonl"
        return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []

    def test_ac_91a_tagged_case_gets_its_judge_and_untagged_case_none(self):
        r = self.run_eval("demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        by_case = {c["case"]: c for c in self.calls()}
        self.assertEqual(by_case["c1"]["judge"], "sonnet")
        self.assertEqual(by_case["c1"]["judge_flags"], 1)
        self.assertIsNone(by_case["c2"]["judge"])
        self.assertEqual(by_case["c2"]["judge_flags"], 0)

    def test_ac_91a_block_style_tag_is_read_too(self):
        write(self.repo, "skills/demo/evals/c2/prompt.md", "---\ntags:\n  - demo\n  - judge:opus\n---\nAnother.\n")
        self.assertEqual(self.run_eval("demo").returncode, 0)
        self.assertEqual({c["case"]: c["judge"] for c in self.calls()}["c2"], "opus")

    def test_ac_91b_boundary_repeats_carry_the_judge(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, boundary:AC-1, judge:sonnet]\n---\nDo it.\n")
        r = self.run_eval("demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c1 = [c for c in self.calls() if c["case"] == "c1"]
        self.assertEqual(len(c1), 1)
        self.assertEqual((c1[0]["runs"], c1[0]["judge"]), (3, "sonnet"))

    def test_ac_91c_base_check_run_carries_the_judge(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, judge:sonnet]\n---\nDo it, changed.\n")
        r = self.run_eval("demo", "--base", self.base)
        base_calls = [c for c in self.calls() if c["base"]]
        self.assertEqual([c["case"] for c in base_calls], ["c1"], r.stdout + r.stderr)
        self.assertEqual(base_calls[0]["judge"], "sonnet")

    def test_experiment_arms_carry_the_judge(self):
        write(self.repo, "experiments/0001-demo-prose.yaml", PREREG)
        write(self.repo, "experiments/0001-demo-prose/minimal.md", "---\nname: demo\n---\nMINIMAL TEXT\n")
        r = self.run_eval("demo", "--experiment", "0001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c1 = [c for c in self.calls() if c["case"] == "c1"]
        self.assertEqual({c["skill"] for c in c1}, {"FULL TEXT", "MINIMAL TEXT"})
        self.assertTrue(all(c["judge"] == "sonnet" for c in c1), c1)

    def test_baseline_run_carries_the_judge_once(self):
        r = self.run_eval("demo", "--baseline")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c1 = [c for c in self.calls() if c["case"] == "c1"]
        self.assertEqual([(c["ablation"], c["judge"], c["judge_flags"]) for c in c1],
                         [("with-without", "sonnet", 1)])

    def test_bad_judge_tag_fails_its_case_without_running_it(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, judge:gpt-4]\n---\nDo it.\n")
        r = self.run_eval("demo")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"FAIL\s+c1\s+\(judge tag")
        self.assertEqual([c["case"] for c in self.calls()], ["c2"])

    def test_ac_92a_record_names_the_judge_of_a_tagged_case_only(self):
        r = self.run_eval("demo", "--record")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cases = self.history()[-1]["cases"]
        self.assertEqual(cases["c1"]["judge"], "sonnet")
        self.assertNotIn("judge", cases["c2"])


if __name__ == "__main__":
    unittest.main()
