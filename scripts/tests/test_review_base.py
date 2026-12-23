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


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def write(repo, rel, text):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def commit(repo, msg, rel="f.txt", text=None):
    write(repo, rel, text if text is not None else msg + "\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", msg)
    return git(repo, "rev-parse", "HEAD").strip()


def init_repo(prefix):
    repo = tempfile.mkdtemp(prefix=prefix)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "t")
    git(repo, "config", "commit.gpgsign", "false")
    return repo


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

    def push(self, rsha):
        lsha = git(self.repo, "rev-parse", "HEAD").strip()
        stdin = f"refs/heads/feat/x {lsha} refs/heads/feat/x {rsha}\n"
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
# is a yes/no check, not a base). Shell: `git merge-base ...`; Python: a list with "merge-base".
MERGE_BASE_CALL = re.compile(r"git\W{1,6}merge-base(?!\W{0,6}--is-ancestor)")


def finds_a_base(text):
    return [l.strip() for l in text.splitlines()
            if MERGE_BASE_CALL.search(l) and not l.lstrip().startswith("#")]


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

    def test_ac_55a_fails_on_329e6cc_pre_push(self):
        # 329e6cc's pre-push, line 42: the hook computed its own base.
        line = '    base=$(git merge-base "$lsha" origin/main 2>/dev/null || git merge-base "$lsha" main 2>/dev/null) || continue'
        self.assertTrue(finds_a_base(line))

    def test_ac_55a_near_misses(self):
        self.assertFalse(finds_a_base('run(["git", "merge-base", "--is-ancestor", rev, BASE], check=False)'))
        self.assertFalse(finds_a_base('subprocess.run(["git", "merge-base", "--is-ancestor", base, push_base],'))
        self.assertFalse(finds_a_base("# the merge-base with origin's default branch"))
        self.assertTrue(finds_a_base('r = git("merge-base", "HEAD", ref, check=False)'))
        self.assertTrue(finds_a_base('mb=$(git merge-base "$lsha" origin/main)'))
        self.assertTrue(finds_a_base("subprocess.run(['git', 'merge-base', 'HEAD', 'origin/main'])"))
        self.assertFalse(finds_a_base("git merge-base --is-ancestor A B"))


if __name__ == "__main__":
    unittest.main()
