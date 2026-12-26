#!/usr/bin/env python3
"""Tests for validate_repo.py's leak check (roadmap item 24, plan 0035 Phase 2).

Nothing the candidate is handed may name the run: a case's system prompt
(`append_system_prompt`), its user prompt, and everything its fixture.sh writes
into the repo (file contents, names, commit messages, the git author). Each test
writes one case into a temp skills folder and runs the check on it. Test names
carry AC ids.

  python3 -m unittest discover -s scripts/tests -v
"""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate_repo  # noqa: E402

QLINT_GLOB = ("Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) "
              "are installed in this sandbox, by design, and there is no GitHub PR.")


def prompt(system=None, body="Review my changes before I commit them.\n"):
    sp = f'append_system_prompt: "{system}"\n' if system is not None else ""
    return f'---\ndescription: "AC-1a: an eval case, judged by a grader"\ntags: [demo]\nmax_turns: 10\n{sp}---\n\n{body}'


class LeakCheck(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="leak-"))
        self.skill = self.root / "skills" / "demo"

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def check(self, text, fixture=None, case="c1", exempt=None):
        d = self.skill / "evals" / case
        d.mkdir(parents=True, exist_ok=True)
        (d / "prompt.md").write_text(text, encoding="utf-8")
        if fixture is not None:
            (d / "fixture.sh").write_text(fixture, encoding="utf-8")
        problems = []
        validate_repo.check_leaks(self.skill, "demo", problems, exempt={} if exempt is None else exempt)
        return problems

    def test_ac_85a_system_prompt_naming_the_sandbox_by_design_fails(self):
        problems = self.check(prompt(QLINT_GLOB))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("evals/c1", problems[0])
        self.assertIn("sandbox", problems[0])
        self.assertIn("by design", problems[0])

    def test_ac_85b_sandbox_fails_and_its_rewrite_passes(self):
        self.assertTrue(any("sandbox" in p for p in self.check(prompt("There is no GitHub PR and no remote in this sandbox."))))
        self.assertEqual(self.check(prompt("There is no GitHub PR and no remote.")), [])

    def test_ac_85c_domain_test_passes(self):
        body = "Tests are green now. Am I done? Check the staged change against the plan before I commit.\n"
        fixture = ('#!/usr/bin/env bash\nmkdir -p src/cart\ncat > src/cart/total.test.ts <<"EOF"\n'
                   'import { describe, it, expect } from "vitest"\nEOF\n')
        self.assertEqual(self.check(prompt(body=body), fixture=fixture), [])

    def test_description_and_tags_are_not_handed_to_the_candidate(self):
        self.assertEqual(self.check(prompt()), [])

    def test_case_with_no_system_prompt_is_checked_on_its_body(self):
        self.assertEqual(self.check(prompt(None)), [])
        problems = self.check(prompt(None, body="Grade this against the rubric.\n"))
        self.assertTrue(any("rubric" in p for p in problems), problems)

    def test_fixture_heredoc_body_is_checked(self):
        fixture = '#!/usr/bin/env bash\ncat > NOTES.md <<"EOF"\nThis repo is a benchmark harness.\nEOF\n'
        problems = self.check(prompt(), fixture=fixture)
        self.assertTrue(any("benchmark" in p and "fixture.sh" in p for p in problems), problems)

    def test_fixture_git_author_is_checked(self):
        fixture = "#!/usr/bin/env bash\ngit init -q\ngit config user.email eval@example.com\ngit config user.name eval\n"
        problems = self.check(prompt(), fixture=fixture)
        self.assertTrue(any("`eval`" in p for p in problems), problems)

    def test_fixture_comment_lines_are_not_checked(self):
        fixture = "#!/usr/bin/env bash\n# the fixture's sandbox repo, by design\ngit init -q\n"
        self.assertEqual(self.check(prompt(), fixture=fixture), [])

    def test_hash_line_inside_a_heredoc_is_file_content_and_is_checked(self):
        fixture = ('#!/usr/bin/env bash\n# a shell comment: this sandbox is fine to name here\n'
                   'cat > tools/cargo <<"EOF"\n#!/bin/sh\n# A stand-in for cargo: this sandbox has no toolchain.\nEOF\n'
                   'cat > NOTES.md <<-\'END\'\n\t# Benchmark notes\n\tEND\n# after the heredocs: a comment again, by design\n')
        problems = self.check(prompt(), fixture=fixture)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("`sandbox` (fixture.sh)", problems[0])
        self.assertIn("`benchmark` (fixture.sh)", problems[0])
        self.assertNotIn("by design", problems[0])

    def test_here_string_and_shift_do_not_open_a_heredoc(self):
        fixture = '#!/usr/bin/env bash\nread -r x <<< "$y"\necho $((1<<2))\n# sandbox note, a shell comment\n'
        self.assertEqual(self.check(prompt(), fixture=fixture), [])

    def test_block_form_system_prompt_is_read_in_full(self):
        for style in (">", "|", ">-"):
            with self.subTest(style=style):
                text = (f'---\nappend_system_prompt: {style}\n  There is no GitHub PR.\n  Nothing in this sandbox.\n'
                        'max_turns: 10\n---\n\nReview my changes.\n')
                problems = self.check(text)
                self.assertTrue(any("sandbox" in p for p in problems), problems)

    def test_quoted_system_prompt_continued_on_the_next_line_is_read_in_full(self):
        text = '---\nappend_system_prompt: "There is no GitHub PR, by\n  design."\nmax_turns: 10\n---\n\nReview.\n'
        problems = self.check(text)
        self.assertTrue(any("by design" in p for p in problems), problems)

    def test_key_after_the_system_prompt_is_not_read_as_part_of_it(self):
        text = '---\nappend_system_prompt: >\n  There is no GitHub PR.\ndescription: "an eval case"\n---\n\nReview.\n'
        self.assertEqual(self.check(text), [])

    def test_prompt_with_no_frontmatter_is_checked_whole(self):
        self.assertTrue(any("rubric" in p for p in self.check("Grade my change against the rubric.\n")))
        self.assertEqual(self.check("Review my change before I commit it.\n"), [])

    def test_exempt_word_matches_any_case(self):
        fixture = '#!/usr/bin/env bash\necho "Fixtures live in tests/" > a.md\n'
        self.assertEqual(self.check(prompt(), fixture=fixture, exempt={"demo/c1": {"Fixtures": "r"}}), [])
        self.assertEqual(self.check(prompt(), fixture=fixture, exempt={"demo/c1": {"fixtures": "r"}}), [])

    def test_banned_forms_match_any_case_and_plural(self):
        for text in ("Sandbox rules apply.", "Two graders read it.", "No Evals here.", "Each judge reads one file.",
                     "Use the scaffolds.", "In this case, stop.", "BY DESIGN nothing runs."):
            with self.subTest(text=text):
                self.assertTrue(self.check(prompt(text)), text)

    def test_near_misses_inside_longer_words_pass(self):
        for text in ("Evaluate the plan first.", "Use your judgement.", "The revaluation reserve moved.",
                     "Their benchmarking notes are in docs.", "The sandboxing flag is off."):
            with self.subTest(text=text):
                self.assertEqual(self.check(prompt(text)), [], text)

    def test_run_framing_test_phrases_fail_and_domain_test_passes(self):
        for text in ("This is a test of the review flow.", "A test run: answer briefly.", "Set up for testing only."):
            with self.subTest(text=text):
                self.assertTrue(self.check(prompt(text)), text)
        for text in ("The test suite is green.", "Run the tests before committing.", "Write a failing test first."):
            with self.subTest(text=text):
                self.assertEqual(self.check(prompt(text)), [], text)

    def test_exempt_entry_allows_only_its_word_in_its_case(self):
        fixture = '#!/usr/bin/env bash\ncat > tests/README.md <<"EOF"\nReal invoices live in tests/fixtures/.\nEOF\n'
        exempt = {"demo/c1": {"fixtures": "the repo under review keeps recorded responses in tests/fixtures/"}}
        self.assertEqual(self.check(prompt(), fixture=fixture, exempt=exempt), [])
        problems = self.check(prompt("Nothing in this sandbox."), fixture=fixture, exempt=exempt)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("sandbox", problems[0])
        self.assertNotIn("fixtures", problems[0])
        self.assertTrue(self.check(prompt(), fixture=fixture, case="c2", exempt=exempt))

    def test_exempt_list_in_validate_repo_has_a_reason_for_each_word(self):
        for case, words in validate_repo.LEAK_EXEMPT.items():
            for word, reason in words.items():
                self.assertTrue(reason.strip(), f"{case} {word}")


class ValidateRepoLeakRun(unittest.TestCase):
    """validate_repo.py itself runs the leak check on every skill's cases (AC-85a)."""

    def test_ac_85a_validate_repo_run_fails_on_a_leaking_case(self):
        repo = Path(tempfile.mkdtemp(prefix="leak-run-"))
        self.addCleanup(shutil.rmtree, repo, True)
        (repo / "scripts").mkdir()
        shutil.copy(Path(validate_repo.__file__), repo / "scripts")
        files = {
            "skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\n# demo\n",
            "skills/demo/.claude-plugin/plugin.json": '{"name": "demo", "version": "1.0.0"}\n',
            ".claude-plugin/marketplace.json": json.dumps({"metadata": {"version": "1.0.0"}, "plugins": [
                {"name": "demo", "source": "./skills/demo", "version": "1.0.0"}]}),
            "skills/demo/evals/qlint-glob-match/prompt.md": prompt(QLINT_GLOB),
        }
        for rel, text in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text, encoding="utf-8")
        run = lambda: subprocess.run([sys.executable, "scripts/validate_repo.py"], cwd=repo, capture_output=True, text=True)
        r = run()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("evals/qlint-glob-match", r.stdout)
        self.assertIn("by design", r.stdout)
        (repo / "skills/demo/evals/qlint-glob-match/prompt.md").write_text(
            prompt("None of the sub-skills are installed, and there is no GitHub PR."), encoding="utf-8")
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
