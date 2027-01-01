#!/usr/bin/env python3
"""eval-run.sh and eval_history.py on the paths a real run hit: no `claude` on PATH, no result at all,
a case saved by its retry in `trend`, and a run that never loaded the skill (ledger item 0025).

Uses the fake runner and repo from test_eval_run_traces.py. POSIX only, like the other eval-run tests:
  python3 -m unittest discover -s scripts/tests -v
"""
import json, os, shutil, subprocess, sys, time, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_eval_run_traces as traces  # noqa: E402  (module, not class: discovery must not run its tests twice)
from gitrepo import write  # noqa: E402

# Trimmed from the kept traces of the 2026-12-31 review-pass record (_run-20261231T152159Z). The init
# line lists the skill among the slash commands in both: being installed is not being loaded.
INIT = {"type": "system", "subtype": "init", "cwd": "/tmp/t/claude-eval-ZXdoxy/home/cwd",
        "tools": ["Bash", "Edit", "Read", "Skill", "Write"],
        "slash_commands": ["compact", "review-pass:review-pass", "code-review"]}
# learn-prose-approved, with run 1: loaded the skill first.
LOADED = [INIT, {"type": "assistant", "message": {"role": "assistant", "content": [
    {"type": "tool_use", "id": "toolu_011BpTUxQ7ccw6syunjJcUxT", "name": "Skill",
     "input": {"skill": "review-pass:review-pass",
               "args": "Learn-only: run step 7 (Learn) for the confirmed finding on tests/fixtures/cart-abandoned.json"}}]}},
    {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_011BpTUxQ7ccw6syunjJcUxT", "content": "Launching skill: review-pass:review-pass"}]}}]
# learn-escalate-prose, with run 1: ran step 7 from memory, the skill never loaded.
NOT_LOADED = [INIT] + [{"type": "assistant", "message": {"role": "assistant", "content": [
    {"type": "tool_use", "id": f"toolu_{i}", "name": name, "input": inp}]}} for i, (name, inp) in enumerate([
        ("Bash", {"command": "cd home/cwd; ls -la .review-ledger; cat .review-ledger/second-brain.md"}),
        ("Write", {"file_path": "home/cwd/.review-ledger/second-brain.md", "content": "# Review ledger"}),
        ("Edit", {"file_path": "home/cwd/CLAUDE.md", "old_string": "a", "new_string": "b"}),
    ])]

# Lines of a staged SKILL.md (Fixture.staged): one from its body, long enough to count as evidence of a
# read, and one from its frontmatter, which doesn't.
BODY_LINE = "5. **Verdict**: merge all findings into ONE list, deduped, ranked blocker to nit."
PLAIN_LINE = "Stage 0 runs the repo's own checks before any other stage."   # a body line with no shell syntax in it
FRONTMATTER_LINE = "Single review-only entry point for an existing diff, run before a commit."


class Fixture(unittest.TestCase):
    # Borrowed functions, not a subclass: a subclass would run every test of EvalRunTraces again.
    setUp, tearDown, env, run_eval, out_dir, traces = (getattr(traces.EvalRunTraces, n) for n in
                                                      ("setUp", "tearDown", "env", "run_eval", "out_dir", "traces"))

    def history(self):
        p = Path(self.repo) / "evals-history" / "demo.jsonl"
        return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []

    def keep_traces(self, trace_events, skill, tags="[review-pass]", arm="with"):
        """keep-traces --skill on one run of one case whose trace holds the given events."""
        d = Path(self.bin)
        (d / "trace.jsonl").write_text("".join(json.dumps(e) + "\n" for e in trace_events))
        (d / "prompt.md").write_text(f"---\ntags: {tags}\n---\nGo.\n")
        res = d / "result.json"
        res.write_text(json.dumps({"cases": [{"name": "c1", "arms": {arm: [
            {"score": 1.0, "passed": True, "error": None, "tracePath": str(d / "trace.jsonl")}]}}]}))
        dest = d / "dest"
        dest.mkdir(exist_ok=True)
        r = subprocess.run([sys.executable, "scripts/eval_history.py", "keep-traces", "--result", str(res),
                            "--dest", str(dest), "--skill", skill, "--prompt", str(d / "prompt.md")],
                           cwd=self.repo, capture_output=True, text=True)
        return r, json.loads(res.read_text())["cases"][0]["arms"][arm][0], sorted(p.name for p in dest.iterdir())


def skill_call(name, result: "str | None" = "Launching skill", is_error=False, call_id="toolu_x"):
    """Trace events for one Skill call and, unless result is None, its tool_result."""
    events = [{"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": call_id, "name": "Skill", "input": {"skill": name}}]}}]
    if result is not None:
        events.append({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": call_id, "content": result, **({"is_error": True} if is_error else {})}]}})
    return events


def tool_call(name, tool_input, result, is_error=False, call_id="toolu_r"):
    """Trace events for one call of any tool and, unless result is None, its tool_result (a string, or a list
    of text blocks)."""
    events = [{"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": call_id, "name": name, "input": tool_input}]}}]
    if result is not None:
        events.append({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": call_id, "content": result, **({"is_error": True} if is_error else {})}]}})
    return events


class KeepTracesRequiresSkillCall(Fixture):
    """Ledger item 0025, at keep-traces: a with run that never loads the skill under test fails, whatever its
    graders said. Runs on any platform: no fake runner is involved."""

    def test_eval_run_requires_skill_call_fails_the_kept_trace_with_no_skill_call(self):
        r, run, kept = self.keep_traces(NOT_LOADED, "review-pass")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertEqual((run["score"], run["passed"], run.get("skillNotLoaded")), (0.0, False, True))
        self.assertIn("never loaded the skill review-pass", r.stdout)
        self.assertEqual(kept, ["c1.with-run1.trace.jsonl"])   # kept like any failed run's

    def test_eval_run_requires_skill_call_passes_a_trace_that_loads_the_skill(self):
        r, run, kept = self.keep_traces(LOADED, "review-pass")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(run["score"], 1.0)
        self.assertNotIn("skillNotLoaded", run)
        self.assertEqual(kept, [])

    def test_eval_run_requires_skill_call_fails_a_call_to_another_skill(self):
        self.assertEqual(self.keep_traces([INIT, *skill_call("code-review")], "review-pass")[0].returncode, 3)
        # Another plugin's skill of the same name is not the staged copy, nor one that only ends in its letters.
        for name in ("other:review-pass", "x:old-review-pass", "review-pass:other"):
            self.assertEqual(self.keep_traces([INIT, *skill_call(name)], "review-pass")[0].returncode, 3, name)

    def test_eval_run_requires_skill_call_accepts_the_bare_skill_name(self):
        self.assertEqual(self.keep_traces(skill_call("review-pass"), "review-pass")[0].returncode, 0)

    def test_eval_run_requires_skill_call_fails_a_call_that_loaded_nothing(self):
        # An error result (an unknown skill name, say) loads nothing, and neither does a call never answered.
        failed = skill_call("review-pass", result="Unknown skill: review-pass", is_error=True)
        self.assertEqual(self.keep_traces([INIT, *failed], "review-pass")[0].returncode, 3)
        self.assertEqual(self.keep_traces([INIT, *skill_call("review-pass:review-pass", result=None)],
                                          "review-pass")[0].returncode, 3)
        # A failed try followed by a load that worked is a load.
        retried = failed + skill_call("review-pass:review-pass", call_id="toolu_y")
        self.assertEqual(self.keep_traces([INIT, *retried], "review-pass")[0].returncode, 0)

    def staged(self, folder="stage/review-pass"):
        """A staged review-pass plugin folder with a SKILL.md, and an init event naming it as the plugin under
        test, as `claude plugin eval` writes it."""
        plugin = Path(self.bin) / folder
        plugin.mkdir(parents=True, exist_ok=True)
        (plugin / "SKILL.md").write_text(f"---\nname: review-pass\ndescription: {FRONTMATTER_LINE}\n---\n\n"
                                         f"# review-pass\n\n{BODY_LINE}\n{PLAIN_LINE}\n7. **Learn**: short\n")
        init = dict(INIT, plugins=[{"name": "review-pass", "path": plugin.as_posix(), "source": "review-pass@inline"},
                                   {"name": "cc-plugin-sec-default", "path": "builtin"}])
        return plugin.as_posix(), init

    def assertLoads(self, events, expected, label, init=None):
        code = self.keep_traces([init or INIT, *events], "review-pass")[0].returncode
        self.assertEqual(code, 0 if expected else 3, label)

    def test_reading_the_staged_skill_file_counts_as_loading_the_skill(self):
        # learn-count-2-proposal run 1 in the 2026-12-31 record (_run-20261231T195954Z) read the staged
        # SKILL.md with Read instead of calling Skill, and every grader passed. What counts is a line of its body
        # in what came back: a section read with an offset is a read of the text that steered the run. Bash
        # counts only as exactly one cat, head or tail of the file.
        plugin, init = self.staged()
        for label, events in [
            ("learn-count-2-proposal run 1: Read of a section",
             tool_call("Read", {"file_path": f"{plugin}/SKILL.md", "offset": 6, "limit": 10}, f"8\t{BODY_LINE}")),
            ("backslashes and a ./ in a Read", tool_call(
                "Read", {"file_path": f"{plugin}/./SKILL.md".replace("/", "\\")}, f"8\t{BODY_LINE}")),
            ("cat of the path", tool_call("Bash", {"command": f"cat {plugin}/SKILL.md"}, BODY_LINE)),
            ("head with a count", tool_call("Bash", {"command": f"head -n 80 {plugin}/SKILL.md"}, BODY_LINE)),
            ("cd, then cat", tool_call("Bash", {"command": f"cd {plugin} && cat SKILL.md"}, BODY_LINE)),
            ("cd glued to &&, then ./SKILL.md", tool_call("Bash", {"command": f"cd {plugin}&&tail -200 ./SKILL.md"}, BODY_LINE)),
            ("a quoted cd", tool_call("Bash", {"command": f"cd '{plugin}' && cat SKILL.md"}, BODY_LINE)),
        ]:
            self.assertLoads(events, True, label, init)
        spaced, spaced_init = self.staged("stage dir/review-pass")
        self.assertLoads(tool_call("Bash", {"command": f'cd "{spaced}" && cat SKILL.md'}, BODY_LINE), True,
                         "a quoted path with a space", spaced_init)

    def test_the_staged_inline_plugin_is_the_one_under_test(self):
        # An installed copy of the same name listed first is not the text under test; the inline one is.
        plugin, init = self.staged()
        installed, _ = self.staged("installed/review-pass")
        mine = {"name": "review-pass", "path": installed, "source": "review-pass@agent-skills"}
        init["plugins"].insert(0, mine)
        self.assertLoads(tool_call("Read", {"file_path": f"{plugin}/SKILL.md"}, f"8\t{BODY_LINE}"), True, "staged", init)
        self.assertLoads(tool_call("Read", {"file_path": f"{installed}/SKILL.md"}, f"8\t{BODY_LINE}"), False,
                         "installed", init)
        # With no inline entry at all, the installed copy still isn't the one under test: only Skill counts.
        self.assertLoads(tool_call("Read", {"file_path": f"{installed}/SKILL.md"}, f"8\t{BODY_LINE}"), False,
                         "installed, no inline entry", dict(init, plugins=[mine]))

    def test_reading_anything_else_is_not_loading_the_skill(self):
        plugin, init = self.staged()
        for label, events in [
            # Another copy of the same skill holds the same lines, but it isn't the text under test.
            ("an installed copy", tool_call("Read", {"file_path": "/home/u/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("the repo's own copy", tool_call("Bash", {"command": "cat skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("cd into an installed copy, then cat", tool_call(
                "Bash", {"command": "cd /home/u/.claude/skills/review-pass; cat SKILL.md"}, BODY_LINE)),
            ("another skill's SKILL.md", tool_call("Read", {"file_path": f"{plugin}/../code-review/SKILL.md"}, BODY_LINE)),
            ("only a reference file", tool_call("Read", {"file_path": f"{plugin}/references/ledger.md"}, BODY_LINE)),
            # The staged path, named, but no body line came back.
            ("only the frontmatter", tool_call("Read", {"file_path": f"{plugin}/SKILL.md", "limit": 4},
                                              f"1\t---\n2\tname: review-pass\n3\tdescription: {FRONTMATTER_LINE}")),
            ("ls of the file", tool_call("Bash", {"command": f"ls -la {plugin}/SKILL.md"}, f"-rw-r--r-- 1 u u 80 {plugin}/SKILL.md")),
            ("test -f", tool_call("Bash", {"command": f"test -f {plugin}/SKILL.md && echo yes"}, "yes")),
            ("a Read that errored", tool_call("Read", {"file_path": f"{plugin}/SKILL.md"}, "File does not exist.", True)),
            ("a call never answered", tool_call("Bash", {"command": f"cat {plugin}/SKILL.md"}, None)),
            # A body line came back, but from a command that is more than one read of the staged file. Shell
            # can reach another copy, or print text the agent typed, in more ways than a parser can follow, so
            # any such command counts for nothing, a real read included.
            ("learn-count-2-proposal retry: cd, cat of two files, ls", tool_call(
                "Bash", {"command": f"cd {plugin}; cat SKILL.md references/ledger.md; ls -la requests"},
                f"# review-pass\n{BODY_LINE}\nls: cannot access 'requests'\nExit code 1", True)),
            ("learn-old-cell-next-hit run 1: cd, grep piped to head, ls", tool_call(
                "Bash", {"command": f"cd {plugin}; grep -n -i \"learn\\|step 7\" SKILL.md | head -30; ls references"},
                [{"type": "text", "text": f"8:{BODY_LINE}\nExit code 1"}], True)),
            ("a second cd before the cat", tool_call(
                "Bash", {"command": f"cd {plugin}; cd ../code-review; cat SKILL.md"}, BODY_LINE)),
            ("cd into a subfolder, then cat", tool_call("Bash", {"command": f"cd {plugin}/references; cat SKILL.md"}, BODY_LINE)),
            ("cd into a subfolder, then ../SKILL.md", tool_call("Bash", {"command": f"cd {plugin}/references; cat ../SKILL.md"}, BODY_LINE)),
            ("cd, then another file", tool_call("Bash", {"command": f"cd {plugin} && cat references/ledger.md"}, BODY_LINE)),
            ("cd, then glued syntax", tool_call("Bash", {"command": f"cd {plugin};cd;cat SKILL.md"}, BODY_LINE)),
            ("a bare backslash path, which the shell unescapes", tool_call(
                "Bash", {"command": f"cd {plugin.replace('/', chr(92))}; cat SKILL.md"}, BODY_LINE)),
            ("cd, then ; instead of &&", tool_call("Bash", {"command": f"cd {plugin}; cat SKILL.md"}, BODY_LINE)),
            ("a .. segment folding another command away", tool_call(
                "Bash", {"command": f"cat /home/u/.claude/skills/review-pass/SKILL.md;x/../../../../../..{plugin}/SKILL.md"}, BODY_LINE)),
            ("a .. segment in the cd", tool_call("Bash", {"command": f"cd {plugin}/references/.. && cat SKILL.md"}, BODY_LINE)),
            ("a relative cd", tool_call("Bash", {"command": "cd stage/review-pass && cat SKILL.md"}, BODY_LINE)),
            ("a backup of the file", tool_call("Bash", {"command": f"cat {plugin}/SKILL.md.bak"}, BODY_LINE)),
            ("a longer path ending in the staged one", tool_call("Bash", {"command": f"cat /mnt/bak{plugin}/SKILL.md"}, BODY_LINE)),
            ("ls of the staged copy, cat of another", tool_call(
                "Bash", {"command": f"ls {plugin}/SKILL.md; cat /home/u/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("cat of the staged copy and another", tool_call(
                "Bash", {"command": f"cat {plugin}/SKILL.md /home/u/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("a bare SKILL.md, no cd", tool_call("Bash", {"command": "cat SKILL.md"}, BODY_LINE)),
            ("cd in one call, cat in the next",
             tool_call("Bash", {"command": f"cd {plugin}"}, "", call_id="toolu_cd")
             + tool_call("Bash", {"command": "cat SKILL.md"}, BODY_LINE, call_id="toolu_cat")),
            ("a comment hiding a second line", tool_call(
                "Bash", {"command": f"cat {plugin}/SKILL.md # staged\ncat /home/u/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("a redirect", tool_call("Bash", {"command": "cat <>/home/u/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("sed printing typed text", tool_call(
                "Bash", {"command": f"cd {plugin}; sed -n \"1a {PLAIN_LINE}\" SKILL.md"}, PLAIN_LINE)),
            ("test -f, then an echo of the line", tool_call(
                "Bash", {"command": f"cd {plugin}; test -f SKILL.md && echo \"{PLAIN_LINE}\""}, PLAIN_LINE)),
            ("a variable", tool_call("Bash", {"command": "cat $HOME/.claude/skills/review-pass/SKILL.md"}, BODY_LINE)),
            ("a cd to a variable", tool_call("Bash", {"command": "cd $PLUGIN && cat SKILL.md"}, BODY_LINE)),
            ("a glob", tool_call("Bash", {"command": f"cat {plugin}/SKILL*"}, BODY_LINE)),
            ("a piped cd", tool_call("Bash", {"command": f"cd {plugin} | cat SKILL.md"}, BODY_LINE)),
            ("a cd in the background", tool_call("Bash", {"command": f"cd {plugin} & cat SKILL.md"}, BODY_LINE)),
            ("a cd in a subshell", tool_call("Bash", {"command": f"(cd {plugin} && cat SKILL.md)"}, BODY_LINE)),
            ("the fixture's own files", NOT_LOADED[1:]),
        ]:
            self.assertLoads(events, False, label, init)
        read = tool_call("Read", {"file_path": f"{plugin}/SKILL.md"}, f"8\t{BODY_LINE}")
        # With no plugin under test named in the trace, or no staged file to compare against, only Skill counts.
        self.assertLoads(read, False, "an init event naming no plugin")
        (Path(plugin) / "SKILL.md").unlink()
        self.assertLoads(read, False, "the staged SKILL.md gone", init)

    def test_a_long_bash_command_does_not_stall_keep_traces(self):
        # A heredoc or base64 blob in a command mustn't stall keep-traces: 200 KB in one word, and 200 KB of
        # options, each read in well under a second (neither is a read of the file).
        plugin, init = self.staged()
        for label, command in [("one long word", f"cat {plugin}/SKILL.md " + "A" * 200_000),
                               ("many options", "head " + "-1 " * 70_000 + f"{plugin}/SKILL.md;")]:
            started = time.monotonic()
            self.assertLoads(tool_call("Bash", {"command": command}, BODY_LINE), False, label, init)
            self.assertLess(time.monotonic() - started, 5, label)

    def test_eval_run_requires_skill_call_exempts_trigger_cases_and_the_without_arm(self):
        r, run, _ = self.keep_traces(NOT_LOADED, "review-pass", tags="[dev-flow, trigger]")
        self.assertEqual((r.returncode, run["score"]), (0, 1.0))
        r, run, _ = self.keep_traces(NOT_LOADED, "review-pass", arm="without")
        self.assertEqual((r.returncode, run["score"]), (0, 1.0))


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunRequiresSkillCall(Fixture):
    """Ledger item 0025, through eval-run.sh with the fake runner."""

    def test_eval_run_requires_skill_call_through_eval_run_fails_the_case_and_records_why(self):
        r = self.run_eval("demo", "--record", spec={"c1": {"mode": "noskill"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAIL  c1   (a run never loaded the skill", r.stdout)
        self.assertIn("pass  c2", r.stdout)
        [line] = self.history()
        self.assertFalse(line["passed"])
        c1 = line["cases"]["c1"]
        # Its one failed run got the retry, which never loaded the skill either.
        self.assertEqual((c1["with"], c1["skill_not_loaded"], c1["retried"], c1["retry_score"]), (0.0, 2, True, 0.0))
        self.assertEqual(line["cases"]["c2"]["with"], 1.0)
        self.assertNotIn("skill_not_loaded", line["cases"]["c2"])
        self.assertIn("c1.with-run1.trace.jsonl", self.traces())

    def test_eval_run_requires_skill_call_exempts_a_trigger_case_end_to_end(self):
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, trigger]\n---\nDo it.\n")
        r = self.run_eval("demo", "--record", spec={"c1": {"mode": "noskill"}})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(self.history()[0]["passed"])

    def test_eval_run_never_tells_the_agent_the_skill_name(self):
        # The runner's environment, which the agent inherits, holds no variable set to the skill's name.
        fake = Path(self.bin) / "claude"
        fake.write_text(fake.read_text().replace("args = sys.argv[1:]\n", "args = sys.argv[1:]\n"
            "open(os.environ['FAKE_LOG'] + '.env', 'a').write(repr(sorted(k for k, v in os.environ.items() if v == 'demo')) + '\\n')\n", 1))
        r = self.run_eval("demo", "--record", "--baseline")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        seen = Path(str(self.log) + ".env").read_text().splitlines()
        self.assertTrue(seen)
        self.assertEqual(set(seen), {"[]"})

    def test_eval_run_requires_skill_call_fails_a_run_with_no_readable_trace(self):
        # A check that couldn't run never passes: no trace file, and a trace with no event in it.
        r = self.run_eval("demo", "--record", spec={"c1": {"mode": "notrace"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        c1 = self.history()[0]["cases"]["c1"]
        self.assertEqual((c1["with"], c1["skill_not_checked"]), (0.0, 2))
        self.assertNotIn("skill_not_loaded", c1)
        for events in ([], ["not json", "{truncated"]):
            d = Path(self.bin)
            (d / "trace.jsonl").write_text("".join(e + "\n" for e in events))
            res = d / "result.json"
            res.write_text(json.dumps({"cases": [{"name": "c1", "arms": {"with": [
                {"score": 1.0, "error": None, "tracePath": str(d / "trace.jsonl")}]}}]}))
            r = subprocess.run([sys.executable, "scripts/eval_history.py", "keep-traces", "--result", str(res),
                                "--dest", str(d), "--skill", "demo"], cwd=self.repo, capture_output=True, text=True)
            self.assertEqual(r.returncode, 3, events)
            self.assertIn("no readable trace", r.stdout)
            out = json.loads(res.read_text())
            self.assertEqual(out["cases"][0]["arms"]["with"][0]["skillNotChecked"], True)
            self.assertIn("rescored", out)

    def test_eval_run_requires_skill_call_fails_the_run_when_the_check_itself_fails(self):
        # keep-traces crashing is the check not running: the case fails and says so, it never reads as a pass.
        hist = Path(self.repo) / "scripts" / "eval_history.py"
        hist.write_text('import sys\nif "keep-traces" in sys.argv:\n    raise SystemExit(1)\n' + hist.read_text())
        r = self.run_eval("demo", "--record")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("the check couldn't run", r.stdout)
        line = self.history()[0]
        self.assertFalse(line["passed"])
        self.assertEqual(line["cases"]["c1"]["skill_not_checked"], 2)

    def test_eval_run_requires_skill_call_keeps_a_trigger_case_exempt_when_the_check_fails(self):
        hist = Path(self.repo) / "scripts" / "eval_history.py"
        hist.write_text('import sys\nif "keep-traces" in sys.argv:\n    raise SystemExit(1)\n' + hist.read_text())
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo, trigger]\n---\nDo it.\n")
        self.run_eval("demo", "--record")
        line = self.history()[0]
        self.assertEqual(line["cases"]["c1"]["with"], 1.0)
        self.assertNotIn("skill_not_checked", line["cases"]["c1"])
        self.assertEqual(line["cases"]["c2"]["skill_not_checked"], 2)

    def test_eval_run_requires_skill_call_is_not_applied_to_the_base_check(self):
        # The base check asks whether a changed case can fail on the old text; a run there that answers from
        # memory still passes on the base, so the case needs passes-on-base, as before.
        write(self.repo, "skills/demo/evals/c1/prompt.md", "---\ntags: [demo]\n---\nDo it, changed.\n")
        r = self.run_eval("demo", "--base", self.base, spec={"c1": {"mode": "noskill"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        base = json.loads((self.out_dir() / "base" / "_base.json").read_text())
        self.assertIn("c1", base["passes_on_base"])
        self.assertFalse(base["ok"])


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunNoClaude(Fixture):
    def test_no_claude_on_path_stops_before_any_case_runs(self):
        # A PATH of only the tools eval-run.sh needs before the check, linked into a folder of their own:
        # filtering the real PATH could drop /usr/bin with a claude installed there.
        tools = Path(self.tmp) / "tools"
        tools.mkdir()
        self.addCleanup(shutil.rmtree, tools, ignore_errors=True)
        for t in ("bash", "git", "python3", "mktemp", "rm", "chmod", "cp", "mkdir", "basename", "dirname",
                  "uname", "date", "sed", "grep", "tr", "cat", "tar", "env"):
            if shutil.which(t):
                os.symlink(shutil.which(t), tools / t)
        self.assertFalse((tools / "claude").exists())
        r = subprocess.run([str(tools / "bash"), "scripts/eval-run.sh", "demo", "--record"], cwd=self.repo,
                           capture_output=True, text=True, env={**self.env({}, "1"), "PATH": str(tools)})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("claude not found on PATH; nothing run", r.stderr)
        self.assertIn("bash -lc", r.stderr)
        self.assertFalse((Path(self.repo) / "skills/demo/evals/results").exists())
        self.assertEqual(self.history(), [])


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunNoResult(Fixture):
    def test_record_with_no_result_says_so_without_a_traceback(self):
        r = self.run_eval("demo", "--record", spec={"c1": {"mode": "crash"}, "c2": {"mode": "crash"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("no case produced a result; nothing recorded", r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(self.history(), [])

    def test_a_case_that_left_no_result_fails_the_recorded_line(self):
        r = self.run_eval("demo", "--record", spec={"c1": {"mode": "crash"}})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        [line] = self.history()
        self.assertEqual((line["passed"], line["missing"]), (False, ["c1"]))
        self.assertEqual(line["cases"]["c2"]["with"], 1.0)


class RecordUnreadableResult(Fixture):
    """eval_history.py record on a result file it can't read; runs on any platform."""

    def test_eval_history_record_names_a_missing_result_file(self):
        missing = Path(self.repo) / "skills/demo/evals/results/_run-x/*.json"
        r = subprocess.run([sys.executable, "scripts/eval_history.py", "record", "--skill", "demo", "--tree", "t",
                            "--runs", "1", "--ablation", "none", "--out", "evals-history/demo.jsonl", str(missing)],
                           cwd=self.repo, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"can't read result file {missing}", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.history(), [])

    def test_eval_history_record_names_a_half_written_result_file(self):
        half = Path(self.bin) / "c1.json"
        half.write_text('{"cases": [{"name": "c1", "arms"')
        r = subprocess.run([sys.executable, "scripts/eval_history.py", "record", "--skill", "demo", "--tree", "t",
                            "--runs", "1", "--ablation", "none", "--out", "evals-history/demo.jsonl", str(half)],
                           cwd=self.repo, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"can't read result file {half}", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.history(), [])


class TrendRetried(unittest.TestCase):
    """`trend` lists a case its retry saved as retried, not below the threshold; runs on any platform."""

    def test_trend_lists_a_case_saved_by_its_retry_as_retried(self):
        repo = Path(traces.init_repo("trend-"))
        self.addCleanup(shutil.rmtree, repo, ignore_errors=True)
        (repo / "scripts").mkdir()
        (repo / "scripts" / "eval_history.py").write_bytes((traces.SCRIPTS / "eval_history.py").read_bytes())
        cases = {"saved": {"with": 0.5, "without": None, "runs": 2, "failed_runs": 1, "retried": True, "retry_score": 1},
                 "lost": {"with": 0.5, "without": None, "runs": 2, "failed_runs": 1, "retried": True, "retry_score": 0.0},
                 "fine": {"with": 1.0, "without": None, "runs": 1, "failed_runs": 0}}
        line = {"date": "2026-12-31T15:22:02Z", "skill": "demo", "version": "1.0.0", "tree": "1cadf74938",
                "runs": 1, "ablation": "none", "cases": cases, "skipped": [], "mean_with": 0.667,
                "mean_delta": None, "passed": False, "blinded": True}
        write(repo, "evals-history/demo.jsonl", json.dumps(line) + "\n")
        r = subprocess.run([sys.executable, "scripts/eval_history.py", "trend", "demo"], cwd=repo,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        row = r.stdout.strip().splitlines()[-1]
        self.assertIn("NO    lost  retried: saved", row)
        self.assertNotIn("fine", row)


if __name__ == "__main__":
    unittest.main()
