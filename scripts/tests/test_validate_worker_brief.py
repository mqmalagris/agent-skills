#!/usr/bin/env python3
"""Tests for validate_repo.py's worker-brief check (roadmap item 21, plan 0032).

An own skill whose text says it starts subagents must link dev-flow's worker.md,
unless validate_repo's exempt list names it with a reason. Each test builds a
skill folder in a temp dir and runs the check on it. Test names carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate_repo  # noqa: E402


class WorkerBriefCheck(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="worker-brief-"))
        self.worker = self.root / "dev-flow" / "worker.md"
        self.worker.parent.mkdir(parents=True)
        self.worker.write_text("# worker.md\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def skill(self, name, body, extra=None):
        d = self.root / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "SKILL.md").write_text(f"---\nname: {name}\n---\n\n{body}\n", encoding="utf-8")
        for rel, text in (extra or {}).items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        return d

    def run_check(self, d, exempt=None):
        problems = []
        validate_repo.check_worker_brief(d, d.name, problems, exempt if exempt is not None else {})
        return problems

    def test_ac_79a_starts_subagents_without_link_fails(self):
        d = self.skill("fan-out", "For each file, spawn one Agent per file and collect the reports.")
        problems = self.run_check(d)
        self.assertEqual(len(problems), 1)
        self.assertIn("fan-out", problems[0])
        self.assertIn("worker.md", problems[0])

    def test_ac_79a_keyword_in_a_reference_file_counts(self):
        d = self.skill("fan-out", "See the reference.",
                       {"references/run.md": "Dispatch a subagent per surface."})
        self.assertEqual(len(self.run_check(d)), 1)

    def test_ac_79b_exempt_skill_passes(self):
        d = self.skill("mentions-only", "A subagent that reads this skill applies its rules.")
        self.assertEqual(self.run_check(d, {"mentions-only": "describes subagents, starts none"}), [])

    def test_ac_79c_linked_skill_passes(self):
        d = self.skill("fan-out", "Spawn one Agent per file. Each brief opens with the pointer line "
                                  "for [worker.md](../dev-flow/worker.md).")
        self.assertEqual(self.run_check(d), [])

    def test_ac_79c_dev_flow_links_its_own_file(self):
        d = self.skill("dev-flow", "Hand any subagent its tests; briefs open with [worker.md](worker.md).")
        self.assertEqual(self.run_check(d), [])

    def test_ac_79c_no_keyword_passes(self):
        d = self.skill("plain", "Reads the diff and prints a summary.")
        self.assertEqual(self.run_check(d), [])

    def test_keyword_only_in_evals_is_ignored(self):
        d = self.skill("plain", "Reads the diff.",
                       {"evals/case/prompt.md": "The agent may spawn a subagent here."})
        self.assertEqual(self.run_check(d), [])

    def test_bare_worker_md_mention_without_link_still_fails(self):
        # naming the file in prose is not a link a reader can follow
        d = self.skill("fan-out", "Spawn one Agent per file; see worker.md somewhere.")
        self.assertEqual(len(self.run_check(d)), 1)

    def test_agent_tool_wording_counts(self):
        d = self.skill("fan-out", "Start the checks with the agent tool, one per file.")
        self.assertEqual(len(self.run_check(d)), 1)

    def test_link_from_a_reference_file_resolves_from_that_file(self):
        d = self.skill("fan-out", "See the reference.",
                       {"references/run.md": "Spawn one Agent per surface; briefs point to "
                                             "[worker.md](../../dev-flow/worker.md)."})
        self.assertEqual(self.run_check(d), [])

    def test_dead_link_from_a_nested_file_fails(self):
        # ../dev-flow/worker.md from references/ lands in fan-out/dev-flow/, which isn't there
        d = self.skill("fan-out", "See the reference.",
                       {"references/run.md": "Spawn one Agent per surface; briefs point to "
                                             "[worker.md](../dev-flow/worker.md)."})
        self.assertEqual(len(self.run_check(d)), 1)

    def test_link_to_a_missing_worker_md_fails(self):
        self.worker.unlink()
        d = self.skill("fan-out", "Spawn one Agent per file; [worker.md](../dev-flow/worker.md).")
        self.assertEqual(len(self.run_check(d)), 1)

    def test_link_with_an_anchor_counts(self):
        d = self.skill("fan-out", "Spawn one Agent per file; see [its last section]"
                                  "(../dev-flow/worker.md#for-the-agent-that-starts-subagents).")
        self.assertEqual(self.run_check(d), [])

    def test_repo_exempt_list_gives_a_reason_per_entry(self):
        for name, reason in validate_repo.WORKER_BRIEF_EXEMPT.items():
            self.assertGreaterEqual(len(reason.split()), 4, f"{name} needs a reason, not a word")

    def test_repo_exempt_list_names_real_skills_only(self):
        skills = validate_repo.ROOT / "skills"
        for name in validate_repo.WORKER_BRIEF_EXEMPT:
            self.assertTrue((skills / name / "SKILL.md").exists(), f"{name} is not a skill here")


if __name__ == "__main__":
    unittest.main()
