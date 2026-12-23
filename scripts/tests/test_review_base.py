#!/usr/bin/env python3
"""Integration tests for the review base (ledger item 0015, plan 0022).

scripts/review_base.py is the one place that works out the commit a run diffs
against: the merge-base of the reviewed commit with origin/HEAD, else
origin/main, else main. pre-push, check_eval_edits.py and publish_skill.py take
their base from it, and no other script runs `git merge-base` to find one.
Real git in throwaway repos. Test names carry the AC ids from plan 0022.

  python3 -m unittest discover -s scripts/tests -v
"""
import os, re, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
REPO = SCRIPTS.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitrepo import git, init_repo, write  # noqa: E402


def commit(repo, msg, rel="f.txt", text=None):
    write(repo, rel, text if text is not None else msg + "\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", msg)
    return git(repo, "rev-parse", "HEAD").strip()


def with_helper(repo, *extra):
    (Path(repo) / "scripts").mkdir(exist_ok=True)
    for f in ("review_base.py", *extra):
        shutil.copy(SCRIPTS / f, Path(repo) / "scripts")


def demo_skill(repo):
    write(repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
    write(repo, "skills/demo/SKILL.md", "# demo\n")
    write(repo, "skills/demo/evals/edge/prompt.md", "---\ntags: [demo]\n---\nEdge.\n")
    write(repo, "skills/demo/evals/edge/graders/g.md", "---\ntype: llm\n---\nPASS if X.\n")


class ReviewBase(unittest.TestCase):
    """AC-52: the review base is the merge-base with origin/HEAD, else origin/main, else main."""

    def setUp(self):
        self.repo = init_repo("review-base-")
        self.m = commit(self.repo, "m")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def helper(self, commit_ref="HEAD"):
        with_helper(self.repo)
        return subprocess.run([sys.executable, "scripts/review_base.py", commit_ref], cwd=self.repo,
                              capture_output=True, text=True)

    def test_ac_52a_no_origin_head_uses_origin_main(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "x")
        git(self.repo, "update-ref", "refs/heads/main", commit(self.repo, "later on branch only"))  # local main moved
        r = self.helper()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), self.m)

    def test_ac_52b_origin_head_wins_over_a_stale_origin_main(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        t = commit(self.repo, "t")
        git(self.repo, "update-ref", "refs/remotes/origin/trunk", t)
        git(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "x")
        r = self.helper()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), t)

    def test_ac_52c_no_shared_history_exits_2_naming_every_ref(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "lone")
        commit(self.repo, "lone", rel="g.txt")
        r = self.helper()
        self.assertEqual(r.returncode, 2, r.stdout)
        for ref in ("origin/HEAD", "origin/main", "main"):
            self.assertIn(ref, r.stderr)
        self.assertEqual(r.stdout.strip(), "")

    def test_unknown_commit_is_named_as_unknown_not_unrelated(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        r = self.helper("no-such-ref")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("no such commit", r.stderr)
        self.assertNotIn("shares no history", r.stderr)

    def test_dangling_origin_head_falls_through_to_origin_main(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/gone")
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "x")
        r = self.helper()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), self.m)

    def test_local_main_is_the_last_fallback(self):
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "x")
        r = self.helper()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), self.m)

    def test_module_raises_on_no_base(self):
        with_helper(self.repo)
        git(self.repo, "switch", "-q", "--orphan", "lone")
        commit(self.repo, "lone", rel="g.txt")
        sys.path.insert(0, str(Path(self.repo) / "scripts"))
        try:
            import importlib
            rb = importlib.import_module("review_base")
            importlib.reload(rb)
            # main exists but shares no history with lone, and there's no origin at all
            with self.assertRaises(rb.NoReviewBase) as cm:
                rb.review_base("HEAD", cwd=self.repo)
            self.assertIn("origin/HEAD", str(cm.exception))
        finally:
            sys.path.pop(0)


STUB_EVAL_RUN = '#!/usr/bin/env bash\necho "eval-run $*" >> "$FAKE_LOG"\n'


@unittest.skipIf(sys.platform == "win32", "POSIX only: the stubs are shell-run scripts")
class PrePushReviewBase(unittest.TestCase):
    """AC-53, AC-54a/b: pre-push's base check gets the review base, and no base is loud."""

    def setUp(self):
        self.repo = init_repo("pre-push-base-")
        self.bin = Path(tempfile.mkdtemp(prefix="fake-bin-"))
        claude = self.bin / "claude"
        claude.write_text("#!/bin/sh\nexit 0\n")
        claude.chmod(claude.stat().st_mode | stat.S_IEXEC)
        self.log = self.bin / "log"
        self.log.write_text("")
        (Path(self.repo) / "scripts" / "hooks").mkdir(parents=True)
        with_helper(self.repo, "eval_history.py")
        stub = Path(self.repo) / "scripts" / "eval-run.sh"
        stub.write_text(STUB_EVAL_RUN)
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        shutil.copy(SCRIPTS / "hooks" / "pre-push", Path(self.repo) / "scripts" / "hooks")
        demo_skill(self.repo)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.m = git(self.repo, "rev-parse", "HEAD").strip()
        self.env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "FAKE_LOG": str(self.log)}

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.bin, ignore_errors=True)

    def push(self, rsha, stdin=None):
        lsha = git(self.repo, "rev-parse", "HEAD").strip()
        stdin = stdin or f"refs/heads/feat/x {lsha} refs/heads/feat/x {rsha}\n"
        return subprocess.run(["bash", "scripts/hooks/pre-push"], cwd=self.repo, env=self.env,
                              capture_output=True, text=True, input=stdin)

    def logged(self):
        return self.log.read_text().splitlines()

    def test_ac_53a_second_push_base_check_uses_the_merge_base_not_the_last_push(self):
        git(self.repo, "switch", "-q", "-c", "feat/x")
        p = commit(self.repo, "first push", rel="skills/demo/SKILL.md", text="# demo, v2\n")
        commit(self.repo, "a case reworded", rel="skills/demo/evals/edge/prompt.md",
               text="---\ntags: [demo]\n---\nEdge, reworded.\n")
        git(self.repo, "switch", "-q", "main")
        later = commit(self.repo, "main moves on", rel="other.txt")
        git(self.repo, "update-ref", "refs/remotes/origin/main", later)
        git(self.repo, "switch", "-q", "feat/x")
        r = self.push(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [f"eval-run demo --base {self.m}"], r.stdout + r.stderr)

    def test_ac_53b_first_push_base_check_uses_the_merge_base(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "a case reworded", rel="skills/demo/evals/edge/prompt.md",
               text="---\ntags: [demo]\n---\nEdge, reworded.\n")
        r = self.push("0" * 40)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [f"eval-run demo --base {self.m}"], r.stdout + r.stderr)

    def test_ac_54a_no_base_with_evals_blocks_and_runs_nothing(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "feat/x")    # empties the tree: bring the hook back
        git(self.repo, "checkout", "main", "--", "scripts")
        demo_skill(self.repo)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "orphan with evals")
        r = self.push("0" * 40)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for ref in ("origin/HEAD", "origin/main", "main"):
            self.assertIn(ref, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [])

    def test_ac_54b_orphan_without_evals_passes_with_a_note(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "feat/x")    # empties the tree: bring the hook back
        git(self.repo, "checkout", "main", "--", "scripts")
        commit(self.repo, "site", rel="index.html", text="<p>site</p>\n")
        self.assertNotIn("skills/", git(self.repo, "ls-tree", "-r", "--name-only", "HEAD"))
        r = self.push("0" * 40)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no review base", (r.stdout + r.stderr).lower())
        self.assertEqual(self.logged(), [])

    def test_two_refs_each_get_their_own_base_past_a_ref_with_none(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "site")      # first ref: no base, no evals
        git(self.repo, "checkout", "main", "--", "scripts")
        site = commit(self.repo, "site", rel="index.html", text="<p>site</p>\n")
        git(self.repo, "switch", "-q", "-c", "feat/x", self.m)  # second ref: a changed case
        x = commit(self.repo, "a case reworded", rel="skills/demo/evals/edge/prompt.md",
                   text="---\ntags: [demo]\n---\nEdge, reworded.\n")
        z = "0" * 40
        r = self.push(None, stdin=f"refs/heads/site {site} refs/heads/site {z}\n"
                                  f"refs/heads/feat/x {x} refs/heads/feat/x {z}\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [f"eval-run demo --base {self.m}"], r.stdout + r.stderr)

    def test_branch_deletion_checks_nothing(self):
        r = self.push(None, stdin=f"(delete) {'0' * 40} refs/heads/feat/x {self.m}\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [])
        self.assertNotIn("review base", (r.stdout + r.stderr).lower())

    def test_stderr_on_success_stays_out_of_the_base(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "-c", "feat/x")
        noisy = Path(self.repo) / "scripts" / "review_base.py"
        noisy.write_text("import sys\nsys.stderr.write('a warning\\n')\n" + noisy.read_text(encoding="utf-8"),
                         encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "noisy helper")
        commit(self.repo, "a case reworded", rel="skills/demo/evals/edge/prompt.md",
               text="---\ntags: [demo]\n---\nEdge, reworded.\n")
        r = self.push("0" * 40)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [f"eval-run demo --base {self.m}"], r.stdout + r.stderr)

    def test_no_base_guard_holds_with_a_listing_past_the_pipe_buffer(self):
        # grep -q exits at the first evals path; a long listing after it used to SIGPIPE ls-tree.
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "feat/x")
        git(self.repo, "checkout", "main", "--", "scripts")
        demo_skill(self.repo)
        for i in range(3000):
            write(self.repo, f"skills/demo/references/{'r' * 60}-{i:04d}.md", "r\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "orphan with evals and a long tree")
        r = self.push("0" * 40)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.logged(), [])


class PublishReviewBase(unittest.TestCase):
    """publish_skill takes the eval base check's base from the repo's review_base.py."""

    def setUp(self):
        self.repo = init_repo("publish-base-")
        self.m = commit(self.repo, "m")
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        sys.path.insert(0, str(REPO / "skills" / "publish-skill" / "scripts"))
        import importlib
        self.ps = importlib.import_module("publish_skill")

    def tearDown(self):
        sys.path.pop(0)
        shutil.rmtree(self.repo, ignore_errors=True)

    def test_returns_the_review_base(self):
        git(self.repo, "switch", "-q", "-c", "feat/x")
        with_helper(self.repo)
        commit(self.repo, "later")      # HEAD moves past origin/main: the base stays origin/main's
        self.assertEqual(self.ps.review_base_sha(Path(self.repo)), self.m)

    def test_aborts_naming_the_refs_when_there_is_none(self):
        git(self.repo, "switch", "-q", "--orphan", "lone")
        with_helper(self.repo)
        commit(self.repo, "lone", rel="g.txt")
        with self.assertRaises(SystemExit) as cm:
            self.ps.review_base_sha(Path(self.repo))
        self.assertIn("no review base", str(cm.exception.code))
        self.assertIn("origin/main", str(cm.exception.code))

    def test_aborts_when_the_cache_has_no_helper(self):
        with self.assertRaises(SystemExit) as cm:
            self.ps.review_base_sha(Path(self.repo))
        self.assertIn("no review base", str(cm.exception.code))


class CheckEvalEditsBase(unittest.TestCase):
    """AC-54c, AC-55b: check_eval_edits takes its default base from the helper."""

    def setUp(self):
        self.repo = init_repo("eval-edits-base-")
        with_helper(self.repo, "check_eval_edits.py")
        self.m = commit(self.repo, "m")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def run_check(self):
        return subprocess.run([sys.executable, "scripts/check_eval_edits.py"], cwd=self.repo,
                              capture_output=True, text=True)

    def test_ac_54c_no_base_exits_2_with_the_helpers_message(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)
        git(self.repo, "switch", "-q", "--orphan", "lone")
        with_helper(self.repo, "check_eval_edits.py")
        commit(self.repo, "lone", rel="g.txt")
        r = self.run_check()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        for ref in ("origin/HEAD", "origin/main", "main"):
            self.assertIn(ref, r.stderr)

    def test_ac_55b_follows_origin_head_to_trunk(self):
        git(self.repo, "update-ref", "refs/remotes/origin/main", self.m)   # stale, before the case existed
        demo_skill(self.repo)
        commit(self.repo, "case added on trunk", rel="skills/demo/evals/edge/notes.txt", text="n\n")
        t2 = commit(self.repo, "case edited on trunk", rel="skills/demo/evals/edge/graders/g.md",
                    text="---\ntype: llm\n---\nPASS if X and Y.\n")
        git(self.repo, "update-ref", "refs/remotes/origin/trunk", t2)
        git(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        git(self.repo, "switch", "-q", "-c", "feat/x")
        commit(self.repo, "unrelated", rel="README.md")
        r = self.run_check()
        # From trunk's merge-base the trunk edit is history; from the stale origin/main it would be listed.
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# A script finds a base when it runs `git merge-base` without `--is-ancestor` (an ancestry test
# is a yes/no check, not a base). Read over the whole file, not line by line, so a call split
# across lines or given options first (`git -C dir merge-base`) still counts: a `merge-base`
# that is a quoted word (a list item, a variable's value) or comes within a short reach after
# `git`, with no `--is-ancestor` right after it. Comment lines don't count.
REACH_BACK, REACH_ON = 60, 40


def finds_a_base(text):
    code = "\n".join("" if l.lstrip().startswith("#") else l for l in text.splitlines())
    hits = []
    for m in re.finditer(r"(?<![-\w])merge-base\b", code):
        before = code[max(0, m.start() - REACH_BACK):m.start()]
        after = code[m.end():m.end() + REACH_ON]
        quoted = before.endswith(('"', "'"))
        after_git = re.search(r"\bgit\b[^\n#]*\n?[^\n#]*$", before) is not None
        if (quoted or after_git) and "--is-ancestor" not in after:
            hits.append(code[code.rfind("\n", 0, m.start()) + 1:code.find("\n", m.end()) % (len(code) + 1)].strip())
    return hits


class OneOwner(unittest.TestCase):
    """AC-55a: only review_base.py runs `git merge-base` to find a base."""

    def scripts(self):
        files = [p for p in (REPO / "scripts").rglob("*") if p.is_file() and "tests" not in p.parts]
        files += [p for p in (REPO / "skills").glob("*/scripts/**/*") if p.is_file()]
        return [p for p in files if p.suffix in (".py", ".sh", "") and "__pycache__" not in p.parts]

    def test_ac_55a_only_review_base_finds_a_base(self):
        offenders = {str(p.relative_to(REPO)): finds_a_base(p.read_text(encoding="utf-8", errors="replace"))
                     for p in self.scripts() if p.name != "review_base.py"}
        self.assertEqual({k: v for k, v in offenders.items() if v}, {})

    def test_ac_55a_flags_a_hand_rolled_base_in_shell(self):
        # The pre-push line ledger item 0015 cites (329e6cc): the hook computed its own base.
        line = '    base=$(git merge-base "$lsha" origin/main 2>/dev/null || git merge-base "$lsha" main 2>/dev/null) || continue'
        self.assertTrue(finds_a_base(line))

    def test_ac_55a_near_misses(self):
        # ancestry tests and prose: not a base
        self.assertFalse(finds_a_base('run(["git", "merge-base", "--is-ancestor", rev, BASE], check=False)'))
        self.assertFalse(finds_a_base('subprocess.run(["git", "merge-base", "--is-ancestor", base, push_base],'))
        self.assertFalse(finds_a_base('subprocess.run(["git", "merge-base",\n                "--is-ancestor", a, b])'))
        self.assertFalse(finds_a_base("git merge-base --is-ancestor A B"))
        self.assertFalse(finds_a_base("# the merge-base with origin's default branch"))
        self.assertFalse(finds_a_base('"""<ref> defaults to the merge-base of HEAD with origin."""'))
        # a base, however the call is written
        self.assertTrue(finds_a_base('r = git("merge-base", "HEAD", ref, check=False)'))
        self.assertTrue(finds_a_base('mb=$(git merge-base "$lsha" origin/main)'))
        self.assertTrue(finds_a_base("subprocess.run(['git', 'merge-base', 'HEAD', 'origin/main'])"))
        self.assertTrue(finds_a_base('mb=$(git -C "$dir" merge-base HEAD origin/main)'))
        self.assertTrue(finds_a_base('subprocess.run(["git", "-C", repo, "merge-base", "HEAD", ref])'))
        self.assertTrue(finds_a_base('subprocess.run(["git",\n                "merge-base", "HEAD", ref])'))
        self.assertTrue(finds_a_base('verb = "merge-base"\nsubprocess.run(["git", verb, "HEAD", ref])'))


if __name__ == "__main__":
    unittest.main()
