#!/usr/bin/env python3
"""Integration tests for the boundary check (ledger item 0011, plan 0018).

A case tagged `boundary:<AC id>` sits on one side of a rule that other cases
pin from the other side. When the skill text (everything under skills/<s>/
outside evals/) changed since the base, `eval_history.py record` needs each
boundary case at 3+ runs with none below 0.8, and `covered --need-boundary`
refuses a record whose boundary check could have been dodged with a later
base. Real git in a throwaway repo, fake eval result JSON in place of claude
runs. Test names carry the AC ids from plan 0018.

  python3 -m unittest discover -s scripts/tests -v
"""
import importlib.util, json, os, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


def result(case, scores, error=None):
    arms = [{"score": s, **({"error": error} if error else {})} for s in scores]
    return {"claudeVersion": "test", "startedAt": "2026-12-23T00:00:00Z",
            "cases": [{"name": case, "arms": {"with": arms}}]}


def demo_skill(repo):
    write(repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
    write(repo, "skills/demo/SKILL.md", "# demo\n")
    write(repo, "skills/demo/references/rule.md", "The narrowest rule.\n")
    write(repo, "skills/demo/evals/edge/prompt.md", "---\ntags: [demo, boundary:AC-28]\n---\nEdge.\n")
    write(repo, "skills/demo/evals/edge/graders/g.md", "---\ntype: llm\n---\nPASS if X.\n")
    write(repo, "skills/demo/evals/other/prompt.md", "---\ntags: [demo]\n---\nOther.\n")


class EvalRepeatBoundaryCases(unittest.TestCase):
    def setUp(self):
        self.repo = init_repo("eval-boundary-")
        (Path(self.repo) / "scripts").mkdir()
        shutil.copy(SCRIPTS / "eval_history.py", Path(self.repo) / "scripts")
        demo_skill(self.repo)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/x")
        self.results = Path(self.repo) / "results"
        self.results.mkdir()
        self.hist = Path(self.repo) / "hist.jsonl"

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def py(self, *args, stdin=None):
        return subprocess.run([sys.executable, "scripts/eval_history.py", *args], cwd=self.repo,
                              capture_output=True, text=True, input=stdin)

    def change_rule_text(self):
        write(self.repo, "skills/demo/references/rule.md", "The narrowest rule, reworded.\n")
        git(self.repo, "commit", "-qam", "reword the rule")

    def results_for(self, **scores):
        files = []
        for i, (case, runs) in enumerate(scores.items()):
            for j, batch in enumerate(runs if isinstance(runs[0], list) else [runs]):
                f = self.results / f"{case}-{j}.json"
                f.write_text(json.dumps(result(case, batch)))
                files.append(str(f))
        return files

    def record(self, files, base=True, runs="1"):
        args = ["record", "--skill", "demo", "--tree", "abc123", "--runs", runs, "--ablation", "none",
                "--out", str(self.hist)] + (["--base", self.base] if base else []) + files
        r = self.py(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r, json.loads(self.hist.read_text().splitlines()[-1])

    # AC-44: changed skill text needs each boundary case at 3+ runs, none below 0.8.

    def test_eval_repeat_boundary_cases(self):
        """AC-44a end to end: the rule text changed, edge (boundary:AC-28) scored 1, 0, 1."""
        self.change_rule_text()
        r, line = self.record(self.results_for(edge=[1.0, 0.0, 1.0], other=[1.0]))
        self.assertFalse(line["passed"])
        self.assertFalse(line["boundary"]["ok"])
        self.assertEqual(line["boundary"]["failed"], ["edge"])
        self.assertIn("edge", r.stdout)
        self.assertIn("AC-28", r.stdout)

    def test_ac_44a_one_failed_run_fails_even_when_the_mean_passes(self):
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0, 1.0, 1.0, 1.0, 0.0], other=[1.0]))
        self.assertGreaterEqual(line["cases"]["edge"]["with"], 0.8)
        self.assertFalse(line["passed"])

    def test_ac_44b_three_passing_runs_pass_and_are_recorded(self):
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0, 1.0, 1.0], other=[1.0]))
        self.assertTrue(line["passed"])
        self.assertTrue(line["boundary"]["ok"])
        self.assertTrue(line["boundary"]["text_changed"])
        self.assertEqual(line["boundary"]["cases"], {"edge": "AC-28"})
        self.assertEqual(line["cases"]["edge"]["runs"], 3)
        self.assertEqual(line["cases"]["edge"]["failed_runs"], 0)

    def test_ac_44b_two_runs_are_short(self):
        self.change_rule_text()
        r, line = self.record(self.results_for(edge=[1.0, 1.0], other=[1.0]))
        self.assertFalse(line["passed"])
        self.assertEqual(line["boundary"]["short"], ["edge"])
        self.assertIn("3 runs", r.stdout)

    def test_ac_44c_eval_only_change_needs_one_run(self):
        write(self.repo, "skills/demo/evals/edge/graders/g.md", "---\ntype: llm\n---\nPASS if X and Y.\n")
        git(self.repo, "commit", "-qam", "tighten the grader")
        _, line = self.record(self.results_for(edge=[1.0], other=[1.0]))
        self.assertTrue(line["passed"])
        self.assertFalse(line["boundary"]["text_changed"])

    # AC-45: merged rechecks don't wash out a failed boundary run.

    def test_ac_45a_recheck_does_not_wash_out_a_failed_run(self):
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[[1.0, 0.0, 1.0], [1.0, 1.0, 1.0]], other=[1.0]))
        self.assertEqual(line["cases"]["edge"]["runs"], 6)
        self.assertEqual(line["cases"]["edge"]["failed_runs"], 1)
        self.assertFalse(line["passed"])

    def test_ac_45b_untagged_case_passes_on_its_mean(self):
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0, 1.0, 1.0], other=[[1.0, 0.0, 1.0], [1.0, 1.0, 1.0]]))
        self.assertEqual(line["cases"]["other"]["runs"], 6)
        self.assertAlmostEqual(line["cases"]["other"]["with"], 0.833, places=3)
        self.assertTrue(line["passed"])

    # AC-46: no --base counts as changed.

    def test_ac_46a_record_without_base_treats_text_as_changed(self):
        r, line = self.record(self.results_for(edge=[1.0], other=[1.0]), base=False)
        self.assertFalse(line["passed"])
        self.assertTrue(line["boundary"]["text_changed"])
        self.assertIsNone(line["boundary"]["base"])
        self.assertIn("3 runs", r.stdout)

    # Edge cases from plan 0018.

    def errored_edge(self, name="edge.json"):
        f = self.results / name
        f.write_text(json.dumps({"claudeVersion": "t", "startedAt": "2026-12-23T00:00:00Z", "cases": [
            {"name": "edge", "arms": {"with": [{"score": 1.0}, {"score": 1.0}, {"score": 0.0, "error": "exit 1: 529"}]}}]}))
        return str(f)

    def test_errored_run_is_not_run(self):
        """An errored run (the runner's error field: the agent never ran) neither counts toward the 3 nor fails."""
        self.change_rule_text()
        r, line = self.record([self.errored_edge()] + self.results_for(other=[1.0]))
        self.assertFalse(line["passed"])
        self.assertEqual(line["boundary"]["short"], ["edge"])
        self.assertEqual(line["boundary"]["failed"], [])
        self.assertIn("2 clean run(s)", r.stdout)

    def test_recheck_after_errored_run_passes(self):
        """1, 1, error, then one clean recheck: 3 clean runs, all passing. The errored run's score
        stays out of the mean too, so the line passes."""
        self.change_rule_text()
        _, line = self.record([self.errored_edge()] + self.results_for(edge=[1.0], other=[1.0]))
        self.assertEqual(line["cases"]["edge"]["runs"], 4)
        self.assertEqual(line["cases"]["edge"]["errors"], 1)
        self.assertEqual(line["cases"]["edge"]["with"], 1.0)
        self.assertTrue(line["passed"])

    def test_case_whose_runs_all_errored_fails_as_not_run(self):
        f = self.results / "other.json"
        f.write_text(json.dumps(result("other", [0.0, 0.0], error="exit 1: 529")))
        _, line = self.record([str(f)] + self.results_for(edge=[1.0, 1.0, 1.0]))
        self.assertIsNone(line["cases"]["other"]["with"])
        self.assertFalse(line["passed"])

    def test_record_from_a_subdirectory_still_sees_changed_text(self):
        self.change_rule_text()
        args = [sys.executable, "eval_history.py", "record", "--skill", "demo", "--tree", "abc123", "--runs", "1",
                "--ablation", "none", "--out", str(self.hist), "--base", self.base] + \
            self.results_for(edge=[1.0], other=[1.0])
        r = subprocess.run(args, cwd=Path(self.repo) / "scripts", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        line = json.loads(self.hist.read_text().splitlines()[-1])
        self.assertTrue(line["boundary"]["text_changed"])
        self.assertFalse(line["passed"])

    def test_run_at_exactly_the_threshold_passes(self):
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[0.8, 0.8, 0.8], other=[1.0]))
        self.assertEqual(line["cases"]["edge"]["failed_runs"], 0)
        self.assertTrue(line["passed"])

    def test_two_boundary_cases_are_judged_alone(self):
        write(self.repo, "skills/demo/evals/edge2/prompt.md", "---\ntags: [demo, boundary:AC-28]\n---\nEdge 2.\n")
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0, 1.0, 1.0], edge2=[1.0, 0.0, 1.0], other=[1.0]))
        self.assertEqual(line["boundary"]["failed"], ["edge2"])
        self.assertFalse(line["passed"])

    def test_plugin_json_only_change_counts_as_changed_text(self):
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.1"}\n')
        git(self.repo, "commit", "-qam", "bump")
        r = self.py("boundary-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.stdout.split(), ["edge"])

    def test_skipped_boundary_case_is_short(self):
        self.change_rule_text()
        args = ["record", "--skill", "demo", "--tree", "abc123", "--runs", "1", "--ablation", "none",
                "--skipped", "edge", "--out", str(self.hist), "--base", self.base] + self.results_for(other=[1.0])
        r = self.py(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        line = json.loads(self.hist.read_text().splitlines()[-1])
        self.assertFalse(line["passed"])
        self.assertEqual(line["boundary"]["short"], ["edge"])

    def test_skill_with_no_boundary_cases_passes(self):
        write(self.repo, "skills/demo/evals/edge/prompt.md", "---\ntags: [demo]\n---\nEdge.\n")
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0], other=[1.0]))
        self.assertTrue(line["passed"])
        self.assertEqual(line["boundary"]["cases"], {})

    def test_skill_new_since_base_counts_as_changed(self):
        git(self.repo, "rm", "-rq", "--cached", "skills/demo")
        git(self.repo, "commit", "-qm", "untrack")
        r = self.py("boundary-cases", "--skill", "demo", "--base", "HEAD")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["edge"])

    def test_boundary_cases_lists_nothing_when_text_unchanged(self):
        r = self.py("boundary-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.stdout.split(), [])

    def test_boundary_cases_lists_tagged_cases_when_text_changed(self):
        write(self.repo, "skills/demo/SKILL.md", "# demo, uncommitted edit\n")
        r = self.py("boundary-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.stdout.split(), ["edge"])

    def test_untracked_skill_file_counts_as_changed(self):
        write(self.repo, "skills/demo/references/new.md", "A new reference.\n")
        r = self.py("boundary-cases", "--skill", "demo", "--base", self.base)
        self.assertEqual(r.stdout.split(), ["edge"])

    def test_tag_in_prose_is_not_a_boundary_tag(self):
        write(self.repo, "skills/demo/evals/edge/prompt.md",
              "---\ndescription: \"not a boundary:AC-28 case\"\ntags: [demo]\n---\nEdge.\n")
        self.change_rule_text()
        _, line = self.record(self.results_for(edge=[1.0], other=[1.0]))
        self.assertEqual(line["boundary"]["cases"], {})

    # AC-48: covered --need-boundary refuses a boundary check that could have been dodged.

    def hist_line(self, **extra):
        return json.dumps({"tree": "abc123", "passed": True, **extra}) + "\n"

    def covered(self, stdin):
        return self.py("covered", "--tree", "abc123", "--need-boundary", "--push-base", self.base, stdin=stdin)

    def test_ac_48a_boundary_base_at_branch_head_not_accepted(self):
        self.change_rule_text()
        head = git(self.repo, "rev-parse", "HEAD").strip()
        line = self.hist_line(boundary={"base": head, "text_changed": False, "ok": True})
        self.assertEqual(self.covered(line).returncode, 1)

    def test_ac_48b_boundary_base_at_merge_base_accepted(self):
        line = self.hist_line(boundary={"base": self.base, "text_changed": True, "ok": True})
        self.assertEqual(self.covered(line).returncode, 0)

    def test_ac_48b_text_treated_as_changed_accepted_without_base(self):
        line = self.hist_line(boundary={"base": None, "text_changed": True, "ok": True})
        self.assertEqual(self.covered(line).returncode, 0)

    def test_ac_48c_record_without_boundary_block_not_accepted(self):
        self.assertEqual(self.covered(self.hist_line()).returncode, 1)

    def test_ac_48_need_boundary_requires_push_base(self):
        r = self.py("covered", "--tree", "abc123", "--need-boundary", stdin=self.hist_line())
        self.assertEqual(r.returncode, 2)

    def test_ac_48_failed_record_not_accepted(self):
        line = json.dumps({"tree": "abc123", "passed": False,
                           "boundary": {"base": self.base, "text_changed": True, "ok": False}}) + "\n"
        self.assertEqual(self.covered(line).returncode, 1)


class BoundaryTagFormat(unittest.TestCase):
    """AC-47: validate_repo rejects a boundary tag with no AC id."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("validate_repo", SCRIPTS / "validate_repo.py")
        self.v = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.v)
        self.dir = Path(tempfile.mkdtemp(prefix="boundary-tag-"))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def problems_for(self, tags):
        write(self.dir, "evals/c/prompt.md", f"---\ntags: [{tags}]\n---\nC.\n")
        problems = []
        self.v.check_eval_tags(self.dir, "demo", problems)
        return problems

    def test_ac_47a_bare_boundary_tag_rejected(self):
        p = self.problems_for("demo, boundary")
        self.assertEqual(len(p), 1, p)
        self.assertIn("evals/c", p[0])

    def test_ac_47a_empty_boundary_tag_rejected(self):
        self.assertEqual(len(self.problems_for("demo, boundary:")), 1)

    def test_ac_47a_boundary_tag_with_ac_id_accepted(self):
        self.assertEqual(self.problems_for("demo, boundary:AC-28"), [])

    def test_ac_47a_near_miss_lowercase_id_rejected(self):
        self.assertEqual(len(self.problems_for("demo, boundary:ac-28")), 1)

    def test_ac_47a_near_miss_no_number_rejected(self):
        self.assertEqual(len(self.problems_for("demo, boundary:AC-")), 1)

    def test_ac_47a_near_miss_trailing_text_rejected(self):
        self.assertEqual(len(self.problems_for("demo, boundary:AC-28x")), 1)

    def test_ac_47a_validate_repo_run_fails_on_a_bare_tag(self):
        repo = self.dir / "repo"
        (repo / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPTS / "validate_repo.py", repo / "scripts")
        write(repo, "skills/demo/SKILL.md", "---\nname: demo\ndescription: d\n---\n# demo\n")
        write(repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(repo, ".claude-plugin/marketplace.json", json.dumps({"metadata": {"version": "1.0.0"}, "plugins": [
            {"name": "demo", "source": "./skills/demo", "version": "1.0.0"}]}))
        write(repo, "skills/demo/evals/c/prompt.md", "---\ntags: [demo, boundary]\n---\nC.\n")
        r = subprocess.run([sys.executable, "scripts/validate_repo.py"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("evals/c tag 'boundary'", r.stdout)
        write(repo, "skills/demo/evals/c/prompt.md", "---\ntags: [demo, boundary:AC-1]\n---\nC.\n")
        r = subprocess.run([sys.executable, "scripts/validate_repo.py"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
prompt = Path(args[2])
runs = int(args[args.index("--runs") + 1])
out = Path(args[args.index("--json") + 1])
with open(os.environ["FAKE_LOG"], "a") as fh:
    fh.write(f"{prompt.parent.name} {runs}\n")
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
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-23T00:00:00Z",
    "cases": [{"name": prompt.parent.name, "arms": {"with": [dict(r, tracePath=trace_path()) for r in [{"score": 1.0}] * runs]}}]}))
'''


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class BoundaryShell(unittest.TestCase):
    """eval-run.sh runs boundary cases 3x on changed skill text; pre-push asks for the boundary check
    on such a push (AC-48d: not on an evals-only one) and now triggers on any skill file."""

    def setUp(self):
        self.repo = init_repo("eval-boundary-sh-")
        self.bin = Path(tempfile.mkdtemp(prefix="fake-claude-"))
        fake = self.bin / "claude"
        fake.write_text(FAKE_CLAUDE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.log = self.bin / "log"
        self.log.write_text("")
        (Path(self.repo) / "scripts" / "hooks").mkdir(parents=True)
        for f in ("eval-run.sh", "eval_history.py", "review_base.py"):
            shutil.copy(SCRIPTS / f, Path(self.repo) / "scripts")
        shutil.copy(SCRIPTS / "hooks" / "pre-push", Path(self.repo) / "scripts" / "hooks")
        write(self.repo, ".gitignore", "skills/*/evals/results/\n")
        demo_skill(self.repo)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/x")
        self.env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "FAKE_LOG": str(self.log),
                    "EVAL_PAR": "1"}

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.bin, ignore_errors=True)

    def ran(self):
        return sorted(self.log.read_text().split("\n")[:-1])

    def eval_run(self, *args):
        return subprocess.run(["bash", "scripts/eval-run.sh", "demo", *args], cwd=self.repo, env=self.env,
                              capture_output=True, text=True)

    def test_eval_run_runs_boundary_cases_three_times_on_changed_text(self):
        write(self.repo, "skills/demo/references/rule.md", "Reworded.\n")
        git(self.repo, "commit", "-qam", "reword")
        r = self.eval_run("--base", self.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.ran(), ["edge 3", "other 1"])

    def test_eval_run_keeps_one_run_when_text_unchanged(self):
        write(self.repo, "skills/demo/evals/edge/graders/g.md", "---\ntype: llm\n---\nPASS if X and Y.\n")
        git(self.repo, "commit", "-qam", "grader")
        r = self.eval_run("--base", self.base)
        # The base check also runs edge once (and fails it: the fake passes everything), so only
        # the run counts are this test's business.
        self.assertNotIn("boundary case(s) x", r.stdout)
        self.assertNotIn("edge 3", self.ran())
        self.assertIn("other 1", self.ran())

    def test_eval_run_gives_boundary_cases_more_runs_when_asked(self):
        r = self.eval_run("--runs", "5")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.ran(), ["edge 5", "other 5"])

    def test_eval_run_without_base_runs_boundary_cases_three_times(self):
        r = self.eval_run()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.ran(), ["edge 3", "other 1"])

    def test_eval_run_fails_when_a_boundary_run_fails(self):
        fake = self.bin / "claude"
        fake.write_text(FAKE_CLAUDE.replace('[{"score": 1.0}] * runs', '[{"score": 1.0}] * (runs - 1) + [{"score": 0.0}]'))
        r = self.eval_run()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("AC-28", r.stdout + r.stderr)

    def pre_push(self, history_line=None):
        lsha = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.base)
        if history_line is not None:
            write(self.repo, "evals-history/demo.jsonl", history_line)
            git(self.repo, "add", "evals-history/demo.jsonl")
            git(self.repo, "commit", "-qm", "record")
            lsha = git(self.repo, "rev-parse", "HEAD").strip()
        stdin = f"refs/heads/feat/x {lsha} refs/heads/feat/x {'0' * 40}\n"
        return subprocess.run(["bash", "scripts/hooks/pre-push"], cwd=self.repo, env=self.env,
                              capture_output=True, text=True, input=stdin)

    def tree(self):
        return git(self.repo, "rev-parse", "HEAD:skills/demo").strip()

    def test_pre_push_runs_on_a_references_only_change(self):
        write(self.repo, "skills/demo/references/rule.md", "Reworded.\n")
        git(self.repo, "commit", "-qam", "reword")
        r = self.pre_push()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.ran(), ["edge 3", "other 1"])

    def test_ac_48a_pre_push_reruns_when_boundary_base_is_branch_head(self):
        write(self.repo, "skills/demo/references/rule.md", "Reworded.\n")
        git(self.repo, "commit", "-qam", "reword")
        head = git(self.repo, "rev-parse", "HEAD").strip()
        line = json.dumps({"tree": self.tree(), "passed": True,
                           "boundary": {"base": head, "text_changed": False, "ok": True}}) + "\n"
        r = self.pre_push(line)
        self.assertNotIn("already has a passing recorded eval", r.stdout)
        self.assertEqual(self.ran(), ["edge 3", "other 1"])

    def test_ac_48b_pre_push_accepts_boundary_base_at_merge_base(self):
        write(self.repo, "skills/demo/references/rule.md", "Reworded.\n")
        git(self.repo, "commit", "-qam", "reword")
        line = json.dumps({"tree": self.tree(), "passed": True,
                           "boundary": {"base": self.base, "text_changed": False, "ok": True}}) + "\n"
        r = self.pre_push(line)
        self.assertIn("already has a passing recorded eval", r.stdout, r.stderr)
        self.assertEqual(self.ran(), [])

    def test_eval_run_strips_crlf_from_windows_python_output(self):
        """Windows python ends each output line with \\r\\n; boundary cases must still match."""
        real = shutil.which("python3")
        wrapper = self.bin / "python3"
        wrapper.write_text(f"#!/usr/bin/env bash\nset -o pipefail\n{real} \"$@\" | sed 's/$/\\r/'\n")
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IEXEC)
        write(self.repo, "skills/demo/references/rule.md", "Reworded.\n")
        git(self.repo, "commit", "-qam", "reword")
        r = self.eval_run("--base", self.base)
        self.assertEqual(self.ran(), ["edge 3", "other 1"], r.stdout + r.stderr)

    def test_ac_48d_evals_only_push_does_not_ask_for_boundary_check(self):
        write(self.repo, "skills/demo/evals/other/prompt.md", "---\ntags: [demo]\n---\nOther, reworded.\n")
        git(self.repo, "commit", "-qam", "reword a case")
        line = json.dumps({"tree": self.tree(), "passed": True, "base_checked": True, "base": self.base}) + "\n"
        r = self.pre_push(line)
        self.assertIn("already has a passing recorded eval", r.stdout, r.stderr)
        self.assertEqual(self.ran(), [])


if __name__ == "__main__":
    unittest.main()
