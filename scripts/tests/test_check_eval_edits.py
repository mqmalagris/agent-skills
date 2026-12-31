#!/usr/bin/env python3
"""Integration tests for scripts/check_eval_edits.py (ledger item 0008).

Each test builds a throwaway repo with one skill and its eval cases, makes a
branch, changes files the way the test names, and runs the check as a
subprocess against the branch's base, asserting what a reviewer would see:
the exit code and the files listed. Test names carry the AC ids from plan 0016.

  python3 -m unittest discover -s scripts/tests -v
"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, write  # noqa: E402


class EvalRepo(unittest.TestCase):
    """A throwaway repo with one skill and one eval case, on a branch off its base; no tests of its own."""
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="eval-edits-")
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "config", "commit.gpgsign", "false")
        (Path(self.repo) / "scripts").mkdir()
        for f in ("check_eval_edits.py", "review_base.py"):
            shutil.copy(SCRIPTS / f, Path(self.repo) / "scripts")
        write(self.repo, "skills/demo/SKILL.md", "# demo\n")
        write(self.repo, "skills/demo/evals/old-case/prompt.md", "---\ntags: [demo]\n---\nDo the thing.\n")
        write(self.repo, "skills/demo/evals/old-case/graders/g.md", "---\ntype: llm\n---\nPASS if X.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/x")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def commit(self, msg):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", msg)

    def check(self):
        return subprocess.run([sys.executable, "scripts/check_eval_edits.py", "--base", self.base],
                              cwd=self.repo, capture_output=True, text=True)


class CheckEvalEdits(EvalRepo):
    def test_ac_42a_existing_case_grader_edited_is_listed(self):
        write(self.repo, "skills/demo/evals/old-case/graders/g.md", "---\ntype: llm\n---\nPASS if X or Y.\n")
        self.commit("loosen grader")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/old-case/graders/g.md", r.stdout)

    def test_ac_42a_new_file_in_existing_case_is_listed(self):
        write(self.repo, "skills/demo/evals/old-case/data.txt", "input the fixture reads\n")
        self.commit("add data")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/old-case/data.txt", r.stdout)

    def test_ac_42b_new_case_added_once_is_not_listed(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS if Z.\n")
        self.commit("add case")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("new-case", r.stdout)

    def test_ac_42c_new_case_grader_edited_in_later_commit_is_listed(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS if Z.\n")
        self.commit("add case")
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS if Z or W.\n")
        self.commit("widen after a failing run")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/new-case/graders/g.md", r.stdout)
        self.assertNotIn("skills/demo/evals/new-case/prompt.md", r.stdout)

    def test_ac_42c_merge_commit_does_not_count_as_an_edit(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        self.commit("add case")
        git(self.repo, "switch", "-q", "main")
        write(self.repo, "README.md", "readme\n")
        self.commit("main moves on")
        git(self.repo, "switch", "-q", "feat/x")
        git(self.repo, "merge", "-q", "--no-edit", "main")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_ac_42d_non_eval_file_is_not_listed(self):
        write(self.repo, "skills/demo/SKILL.md", "# demo\n\nNew rule.\n")
        self.commit("skill text")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("SKILL.md", r.stdout)

    def test_ac_42e_uncommitted_edit_to_existing_case_is_listed(self):
        write(self.repo, "skills/demo/evals/old-case/prompt.md", "---\ntags: [demo]\n---\nDo the thing, name the skill.\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/old-case/prompt.md", r.stdout)

    def test_ac_42e_uncommitted_edit_to_case_added_on_branch_is_listed(self):
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS if Z.\n")
        self.commit("add case")
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS always.\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/new-case/graders/g.md", r.stdout)

    def test_ac_42a_grader_deleted_from_surviving_case_is_listed(self):
        write(self.repo, "skills/demo/evals/old-case/graders/strict.md", "---\ntype: llm\n---\nFAIL unless X.\n")
        self.commit("strict grader")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "rm", "-q", "skills/demo/evals/old-case/graders/strict.md")
        self.commit("drop the strict grader")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/old-case/graders/strict.md", r.stdout)

    def test_ac_42a_renamed_case_edited_in_same_commit_is_listed(self):
        git(self.repo, "mv", "skills/demo/evals/old-case", "skills/demo/evals/old-case-2")
        write(self.repo, "skills/demo/evals/old-case-2/graders/g.md", "---\ntype: llm\n---\nPASS if X or anything.\n")
        self.commit("rename and loosen")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/old-case-2/graders/g.md", r.stdout)

    def test_ac_42a_non_ascii_case_name_is_listed(self):
        write(self.repo, "skills/demo/evals/café/prompt.md", "---\ntags: [demo]\n---\nOne.\n")
        self.commit("add café")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        write(self.repo, "skills/demo/evals/café/prompt.md", "---\ntags: [demo]\n---\nTwo.\n")
        self.commit("edit café")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("café/prompt.md", r.stdout)

    def test_ac_42c_file_added_later_to_new_case_is_listed(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        self.commit("add case")
        write(self.repo, "skills/demo/evals/new-case/graders/lenient.md", "---\ntype: llm\n---\nPASS always.\n")
        self.commit("add a lenient grader after a failing run")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/new-case/graders/lenient.md", r.stdout)

    def test_ac_42e_uncommitted_delete_in_new_case_is_listed(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        write(self.repo, "skills/demo/evals/new-case/graders/g.md", "---\ntype: llm\n---\nPASS if Z.\n")
        self.commit("add case")
        (Path(self.repo) / "skills/demo/evals/new-case/graders/g.md").unlink()
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/new-case/graders/g.md", r.stdout)

    def test_new_case_tagged_passes_on_base_is_listed(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo, passes-on-base]\n---\nNew.\n")
        self.commit("add a case that can't fail, tagged")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passes-on-base", r.stdout)
        self.assertIn("skills/demo/evals/new-case", r.stdout)

    def test_new_case_tagged_trigger_is_listed(self):
        # A trigger tag turns off eval-run.sh's skill-load check, so even a case added with it is the user's call.
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo, trigger]\n---\nNew.\n")
        self.commit("add a case the skill-load check skips")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("gained the `trigger` tag", r.stdout)
        self.assertIn("skills/demo/evals/new-case", r.stdout)

    def test_existing_case_that_gains_trigger_is_listed_under_it(self):
        write(self.repo, "skills/demo/evals/old-case/prompt.md", "---\ntags: [demo, trigger]\n---\nOld.\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        section = r.stdout.split("gained the `trigger` tag", 1)[1]
        self.assertIn("skills/demo/evals/old-case", section)

    def test_case_tagged_trigger_at_the_base_is_not_listed_for_it(self):
        write(self.repo, "skills/demo/evals/old-case/prompt.md", "---\ntags: [demo, trigger]\n---\nOld.\n")
        self.commit("tag it")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        write(self.repo, "skills/demo/notes.md", "not an eval input\n")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("trigger", r.stdout)

    def test_block_list_tag_counts(self):
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags:\n  - demo\n  - \"passes-on-base\"\n---\nNew.\n")
        self.commit("block list")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("skills/demo/evals/new-case", r.stdout)

    def test_bad_base_exits_2(self):
        r = subprocess.run([sys.executable, "scripts/check_eval_edits.py", "--base", "no-such-ref"],
                           cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_deleted_case_is_not_listed(self):
        git(self.repo, "rm", "-rq", "skills/demo/evals/old-case")
        self.commit("drop case")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


EXEMPT = 'WORKER_BRIEF_EXEMPT = {{\n{}}}\n'


def exempt_file(**entries):
    return EXEMPT.format("".join(f'    "{k}": "{v}",\n' for k, v in entries.items()))


class WorkerBriefExemptEntries(unittest.TestCase):
    """validate_repo.py's worker-brief exempt list turns its check off for a skill, and the
    change under review can write it, so an entry added since the base waits on the user."""
    setUp, tearDown = CheckEvalEdits.setUp, CheckEvalEdits.tearDown
    commit, check = CheckEvalEdits.commit, CheckEvalEdits.check

    def test_entry_added_since_the_base_is_listed(self):
        write(self.repo, "scripts/validate_repo.py", exempt_file(demo="describes subagents and starts none"))
        self.commit("exempt demo")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("demo", r.stdout)
        self.assertIn("WORKER_BRIEF_EXEMPT", r.stdout)

    def test_entry_already_at_the_base_is_not_listed(self):
        git(self.repo, "switch", "-q", "main")
        write(self.repo, "scripts/validate_repo.py", exempt_file(demo="describes subagents and starts none"))
        self.commit("exempt demo on main")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-C", "feat/x")
        write(self.repo, "scripts/validate_repo.py",
              exempt_file(demo="mentions subagents in its review notes and starts none"))
        self.commit("reword the reason")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_uncommitted_entry_is_listed(self):
        write(self.repo, "scripts/validate_repo.py", exempt_file(demo="describes subagents and starts none"))
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("demo", r.stdout)

    def test_unreadable_list_is_not_checked(self):
        write(self.repo, "scripts/validate_repo.py", "WORKER_BRIEF_EXEMPT = dict(demo=REASON)\n")
        self.commit("exempt list built at runtime")
        r = self.check()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


class LeakExemptEntries(EvalRepo):
    """A LEAK_EXEMPT entry lets a case hand the candidate a word that names the run, and the change
    under review can write it, so each case and word added since the base waits on the user."""

    def leak_file(self, entries):
        return "LEAK_EXEMPT = " + repr(entries) + "\n"

    def test_word_added_since_the_base_is_listed(self):
        write(self.repo, "scripts/validate_repo.py",
              self.leak_file({"demo/old-case": {"fixtures": "the repo keeps recorded responses in tests/fixtures/"}}))
        self.commit("exempt a word")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("LEAK_EXEMPT", r.stdout)
        self.assertIn("demo/old-case fixtures", r.stdout)

    def test_second_word_for_a_case_already_exempt_is_listed(self):
        git(self.repo, "switch", "-q", "main")
        write(self.repo, "scripts/validate_repo.py", self.leak_file({"demo/old-case": {"fixtures": "recorded responses"}}))
        self.commit("exempt on main")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-C", "feat/x")
        write(self.repo, "scripts/validate_repo.py",
              self.leak_file({"demo/old-case": {"fixtures": "recorded responses, reworded", "sandbox": "x"}}))
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("demo/old-case sandbox", r.stdout)
        self.assertNotIn("demo/old-case fixtures", r.stdout)

    def test_entry_that_is_not_a_dict_of_words_exits_2(self):
        write(self.repo, "scripts/validate_repo.py", self.leak_file({"demo/old-case": "fixtures"}))
        r = self.check()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


PREREG = "skill: review-pass\ncontrol: full\nvariants:\n  domain-only: experiments/0001-review-pass-prose/domain-only.md\ntrials: 3\npromote_if: gap >= {t}\n"
RECORD = '{{"date":"2026-12-24T00:00:00Z","skill":"review-pass","experiment":"0001","arm":"{arm}","cases":{{}}}}\n'


class PreregEdits(EvalRepo):
    """A prereg's goalposts move only with the user once a recorded result cites it (plan 0035)."""

    def setUp(self):
        super().setUp()
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.15"))
        write(self.repo, "experiments/0001-review-pass-prose/domain-only.md", "# domain-only\n")
        self.commit("prereg 0001")

    def test_ac_87b_threshold_edited_after_a_recorded_result_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        self.commit("record experiment 0001")
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        self.commit("lower the bar")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiment 0001 edited after a recorded result", r.stdout)
        self.assertIn("experiments/0001-review-pass-prose.yaml", r.stdout)

    def test_ac_87c_threshold_edited_before_any_record_is_not_listed(self):
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.10"))
        self.commit("change my mind before running")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("experiment 0001", r.stdout)

    def test_arm_file_edited_after_a_recorded_result_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="domain-only"))
        self.commit("record")
        write(self.repo, "experiments/0001-review-pass-prose/domain-only.md", "# domain-only, reworded\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose/domain-only.md", r.stdout)

    def test_edit_in_the_same_commit_as_the_first_record_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        self.commit("record and edit together")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiment 0001 edited after a recorded result", r.stdout)

    def test_edit_with_an_uncommitted_record_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiment 0001 edited after a recorded result", r.stdout)

    def test_record_for_another_experiment_does_not_lock_this_one(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full").replace('"0001"', '"0002"'))
        self.commit("record 0002")
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        self.commit("edit 0001")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_prereg_deleted_after_a_recorded_result_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        self.commit("record")
        git(self.repo, "rm", "-q", "experiments/0001-review-pass-prose.yaml")
        self.commit("drop the prereg")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose.yaml", r.stdout)

    def test_prereg_renamed_after_a_recorded_result_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        self.commit("record")
        git(self.repo, "mv", "experiments/0001-review-pass-prose.yaml", "experiments/0001-other.yaml")
        self.commit("rename the prereg")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose.yaml", r.stdout)

    def test_new_untracked_file_in_the_arm_folder_after_a_record_is_listed(self):
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        self.commit("record")
        write(self.repo, "experiments/0001-review-pass-prose/extra.md", "# slipped in\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose/extra.md", r.stdout)

    def test_record_written_by_eval_history_is_found_by_the_lock(self):
        res = Path(self.repo) / "r.json"
        res.write_text('{"claudeVersion":"x","startedAt":"2026-12-24T00:00:00Z","cases":'
                       '[{"name":"c1","arms":{"with":[{"score":1.0},{"score":1.0}]}}]}')
        shutil.copy(SCRIPTS / "eval_history.py", Path(self.repo) / "scripts")
        subprocess.run([sys.executable, "scripts/eval_history.py", "record", "--skill", "review-pass", "--tree", "t",
                        "--runs", "2", "--ablation", "none", "--out", "evals-history/review-pass.jsonl",
                        "--experiment", "0001", "--arm", "full", "--experiment-run", "x", "--expected", "c1", str(res)],
                       cwd=self.repo, check=True, capture_output=True)
        res.unlink()
        self.commit("record")
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiment 0001 edited after a recorded result", r.stdout)


class PreregMergedWithItsRecord(EvalRepo):
    """A prereg squash-merged together with its first record is settled; a later branch only answers for its own edits."""

    def setUp(self):
        super().setUp()
        git(self.repo, "switch", "-q", "main")
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.15"))
        write(self.repo, "experiments/0001-review-pass-prose/domain-only.md", "# domain-only\n")
        write(self.repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        self.commit("squash: prereg 0001 with its result")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/later")

    def test_unrelated_later_branch_is_not_listed(self):
        write(self.repo, "skills/demo/SKILL.md", "# demo, reworded\n")
        self.commit("unrelated")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_later_branch_editing_the_merged_prereg_is_listed(self):
        write(self.repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        self.commit("lower the bar later")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose.yaml", r.stdout)


class PreregEditsFromTheRootCommit(unittest.TestCase):
    """A repo whose first commit already holds the record: everything about the prereg counts as after it."""

    def test_prereg_edit_after_a_record_in_the_root_commit_is_listed(self):
        repo = tempfile.mkdtemp(prefix="eval-edits-root-")
        self.addCleanup(shutil.rmtree, repo, True)
        git(repo, "init", "-q", "-b", "main")
        git(repo, "config", "user.email", "t@example.com")
        git(repo, "config", "user.name", "t")
        git(repo, "config", "commit.gpgsign", "false")
        (Path(repo) / "scripts").mkdir()
        for f in ("check_eval_edits.py", "review_base.py"):
            shutil.copy(SCRIPTS / f, Path(repo) / "scripts")
        write(repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.15"))
        write(repo, "evals-history/review-pass.jsonl", RECORD.format(arm="full"))
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "root")
        root = git(repo, "rev-parse", "HEAD").strip()
        write(repo, "experiments/0001-review-pass-prose.yaml", PREREG.format(t="0.05"))
        r = subprocess.run([sys.executable, "scripts/check_eval_edits.py", "--base", root],
                           cwd=repo, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("experiments/0001-review-pass-prose.yaml", r.stdout)


if __name__ == "__main__":
    unittest.main()
