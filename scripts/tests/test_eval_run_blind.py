#!/usr/bin/env python3
"""Integration tests for eval-run.sh's staged copy and --experiment (roadmap item 24, plan 0035).

Each test builds a throwaway repo with one skill, copies the scripts into it and
runs eval-run.sh with a fake `claude` on PATH. The fake logs each call: the prompt
path, the eval dir, the runs, the last line of the SKILL.md next to it, and the
files the staged plugin holds. It scores the case by that SKILL.md: 1.0 when it
holds $FAKE_PASS_TEXT, else 0.0. With $FAKE_NO_RESULT set to a case name it writes
no result for that case (a killed run). So a test can tell where the run was
staged and which skill text an arm really ran. Test names carry AC ids.

POSIX only, like test_eval_run_base (the fake is a shell-run script); CLAUDE.md
runs these checks in WSL:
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
eval_dir = args[args.index("--eval-dir") + 1] if "--eval-dir" in args else "evals"
plugin = prompt.parent.parent.parent
skill_md = (plugin / "SKILL.md").read_text()
files = sorted(p.relative_to(plugin).as_posix() for p in plugin.rglob("*") if p.is_file())
with open(os.environ["FAKE_LOG"], "a") as fh:
    fh.write(json.dumps({"prompt": str(prompt), "eval_dir": eval_dir, "runs": runs,
                         "skill": skill_md.splitlines()[-1], "files": files}) + "\n")
if os.environ.get("FAKE_NO_RESULT") == prompt.parent.name:
    sys.exit(1)
score = 1.0 if os.environ["FAKE_PASS_TEXT"] in skill_md else 0.0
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
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-24T00:00:00Z",
    "cases": [{"name": prompt.parent.name, "arms": {"with": [{"score": score, "tracePath": trace_path()}] * runs}}]}))
sys.exit(0 if score >= 0.8 else 1)
'''

# The words a staged path must not hold (the leak check's list, as path components see it).
BANNED = ("eval", "judge", "rubric", "benchmark", "grader", "sandbox", "scaffold", "fixture")

PREREG = """\
skill: demo
control: full
negative_control: minimal
variants:
  minimal: experiments/0001-demo-prose/minimal.md
trials: {trials}
floor: 0.15
promote_if: gap >= 0.15
"""

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunBlind(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("blind-")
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
        write(self.repo, "skills/demo/references/notes.md", "kept next to the skill\n")
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo]\n---\nDo it.\n")
        write(self.repo, "skills/demo/evals/c1/graders/g.md", "---\ntype: llm\n---\nPASS if done.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.bin, ignore_errors=True)

    def run_eval(self, *args, pass_text="FULL TEXT", env_extra=None):
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
               "FAKE_LOG": str(self.log), "FAKE_PASS_TEXT": pass_text, "EVAL_PAR": "1", **(env_extra or {})}
        return subprocess.run(["bash", "scripts/eval-run.sh", *args], cwd=self.repo,
                              capture_output=True, text=True, env=env)

    def calls(self):
        return [json.loads(l) for l in self.log.read_text().splitlines() if l.strip()]

    def history(self):
        f = Path(self.repo) / "evals-history" / "demo.jsonl"
        return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []

    def add_case(self, name):
        write(self.repo, f"skills/demo/evals/{name}/prompt.md", "---\ntags: [demo]\n---\nAnother.\n")

    def test_ac_88a_run_is_staged_outside_the_repo_with_no_banned_word(self):
        r = self.run_eval("demo", "--record")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        [call] = self.calls()
        prompt = Path(call["prompt"])
        self.assertFalse(str(prompt.resolve()).startswith(str(Path(self.repo).resolve())), prompt)
        for part in prompt.parts:
            for word in BANNED:
                self.assertNotIn(word, part.lower(), f"{word!r} in {prompt}")
        self.assertEqual(call["eval_dir"], prompt.parent.parent.name)
        [line] = self.history()
        self.assertIs(line["blinded"], True)

    def test_staged_copy_holds_the_skill_and_its_cases_under_the_neutral_folder(self):
        self.add_case("c2")
        r = self.run_eval("demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        call = self.calls()[0]
        d = call["eval_dir"]
        for f in ("SKILL.md", "references/notes.md", ".claude-plugin/plugin.json", f"{d}/c1/prompt.md",
                  f"{d}/c1/graders/g.md", f"{d}/c2/prompt.md"):
            self.assertIn(f, call["files"])
        self.assertNotIn(f"{d}/prompt.md", call["files"])  # each case keeps its own folder
        self.assertFalse(any(f.startswith("evals/") for f in call["files"]), call["files"])

    def test_staged_copy_is_removed_after_the_run(self):
        self.run_eval("demo")
        self.assertFalse(Path(self.calls()[0]["prompt"]).parents[3].exists())

    def test_two_runs_stage_into_different_folders(self):
        self.run_eval("demo")
        self.run_eval("demo")
        first, second = (Path(c["prompt"]).parents[2] for c in self.calls())
        self.assertNotEqual(first, second)

    def test_ac_88b_staging_failure_exits_2_and_runs_nothing(self):
        r = self.run_eval("demo", env_extra={"TMPDIR": "/nonexistent/nowhere"})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])

    def test_base_check_runs_from_a_staged_copy_too(self):
        git(self.repo, "switch", "-q", "-c", "feat/x")
        write(self.repo, "skills/demo/SKILL.md", "---\nname: demo\n---\nNEW TEXT\n")
        self.add_case("c2")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")
        r = self.run_eval("demo", "--base", self.base, "--base-only", pass_text="NEW TEXT")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        [call] = self.calls()
        self.assertEqual(call["skill"], "FULL TEXT")
        self.assertNotIn("evals", Path(call["prompt"]).parts)

    def test_skill_with_no_cases_exits_0_and_runs_nothing(self):
        shutil.rmtree(Path(self.repo) / "skills/demo/evals/c1")
        (Path(self.repo) / "skills/demo/evals").mkdir(exist_ok=True)
        r = self.run_eval("demo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])

    # --experiment

    def prereg(self, text=None, trials=2):
        write(self.repo, "experiments/0001-demo-prose.yaml", text or PREREG.format(trials=trials))
        write(self.repo, "experiments/0001-demo-prose/minimal.md", "---\nname: demo\n---\nMINIMAL TEXT\n")

    def test_ac_87a_invalid_prereg_refuses_to_run(self):
        # The AC's own prereg: two variants, one trial, no control.
        self.prereg("skill: demo\nvariants:\n  domain-only: experiments/0001-demo-prose/minimal.md\n"
                    "  minimal: experiments/0001-demo-prose/minimal.md\ntrials: 1\npromote_if: gap >= 0.15\n")
        r = self.run_eval("demo", "--experiment", "0001")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no unchanged control", r.stderr)
        self.assertIn("trials must be at least 2", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_missing_prereg_refuses_to_run(self):
        r = self.run_eval("demo", "--experiment", "0009")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("0009", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_experiment_id_that_is_not_4_digits_refuses_to_run(self):
        self.prereg()
        r = self.run_eval("demo", "--experiment", "000?")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.history(), [])

    def test_prereg_for_another_skill_refuses_to_run(self):
        self.prereg()
        write(self.repo, "skills/other/.claude-plugin/plugin.json", '{"name": "other", "version": "1.0.0"}\n')
        write(self.repo, "skills/other/SKILL.md", "---\nname: other\n---\nX\n")
        write(self.repo, "skills/other/evals/c1/prompt.md", "---\ntags: [x]\n---\nDo it.\n")
        r = self.run_eval("other", "--experiment", "0001")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])

    def test_experiment_with_base_refuses_to_run(self):
        self.prereg()
        r = self.run_eval("demo", "--experiment", "0001", "--base", self.base)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])

    def test_experiment_runs_each_arm_with_its_own_text_and_records_it(self):
        self.prereg(trials=2)
        r = self.run_eval("demo", "--experiment", "0001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        by_arm = {c["skill"]: c for c in self.calls()}
        self.assertEqual(set(by_arm), {"FULL TEXT", "MINIMAL TEXT"})
        self.assertTrue(all(c["runs"] == 2 for c in self.calls()))
        lines = self.history()
        self.assertEqual({l["arm"] for l in lines}, {"full", "minimal"})
        self.assertTrue(all(l["experiment"] == "0001" and l["blinded"] is True for l in lines))
        self.assertEqual(len({l["experiment_run"] for l in lines}), 1)
        self.assertEqual(next(l for l in lines if l["arm"] == "minimal")["cases"]["c1"]["with"], 0.0)
        self.assertFalse(any(l.get("incomplete") for l in lines))

    def test_arm_missing_a_case_result_is_recorded_incomplete(self):
        self.add_case("c2")
        self.prereg()
        r = self.run_eval("demo", "--experiment", "0001", env_extra={"FAKE_NO_RESULT": "c2"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = self.history()
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(l["incomplete"] is True and l["missing"] == ["c2"] for l in lines), lines)

    def test_arm_with_no_result_records_no_arm_and_exits_1(self):
        self.prereg()
        r = self.run_eval("demo", "--experiment", "0001", env_extra={"FAKE_NO_RESULT": "c1"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.history(), [])

    def test_arm_that_cannot_stage_runs_nothing_and_records_nothing(self):
        self.prereg()
        arm = Path(self.repo) / "experiments/0001-demo-prose/minimal.md"
        arm.chmod(0)
        try:
            r = self.run_eval("demo", "--experiment", "0001")
        finally:
            arm.chmod(0o644)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.history(), [])

    def test_experiment_records_never_cover_a_push(self):
        self.prereg(trials=2)
        self.run_eval("demo", "--experiment", "0001")
        hist = (Path(self.repo) / "evals-history" / "demo.jsonl").read_text()
        tree = self.history()[0]["tree"]
        r = subprocess.run([sys.executable, "scripts/eval_history.py", "covered", "--tree", tree],
                           cwd=self.repo, input=hist, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
