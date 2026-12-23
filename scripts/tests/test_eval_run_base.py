#!/usr/bin/env python3
"""Integration tests for scripts/eval-run.sh --base (ledger item 0009), the shell half.

Each test builds a throwaway repo with one skill, a base commit and a branch
commit, copies eval-run.sh and eval_history.py into it, and runs
`eval-run.sh <skill> --base <ref> --base-only` with a fake `claude` on PATH.
The fake scores a case by the skill text next to the prompt it was handed:
1.0 when that SKILL.md holds $FAKE_PASS_TEXT, else 0.0, and logs each prompt
path. So a test can tell the base copy really carries the base text, and which
cases ran there. Test names carry the AC ids from plan 0016.

POSIX only, like test_release (the fake is a shell-run script):
  python3 -m unittest discover -s scripts/tests -v
"""
import json, os, re, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
prompt = Path(args[2])
out = Path(args[args.index("--json") + 1])
with open(os.environ["FAKE_LOG"], "a") as fh:
    fh.write(str(prompt) + "\n")
skill_md = (prompt.parent.parent.parent / "SKILL.md").read_text()
score = 1.0 if os.environ["FAKE_PASS_TEXT"] in skill_md else 0.0
out.write_text(json.dumps({"claudeVersion": "fake", "startedAt": "2026-12-23T00:00:00Z",
    "cases": [{"name": prompt.parent.name, "arms": {"with": [{"score": score}]}}]}))
sys.exit(0 if score >= 0.8 else 1)
'''


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def write(repo, rel, text):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


@unittest.skipIf(sys.platform == "win32", "POSIX only: the fake claude is a shell-run script")
class EvalRunBase(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="eval-run-base-")
        self.bin = tempfile.mkdtemp(prefix="fake-claude-")
        fake = Path(self.bin) / "claude"
        fake.write_text(FAKE_CLAUDE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.log = Path(self.bin) / "log"
        self.log.write_text("")
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "config", "commit.gpgsign", "false")
        (Path(self.repo) / "scripts").mkdir()
        for f in ("eval-run.sh", "eval_history.py"):
            shutil.copy(SCRIPTS / f, Path(self.repo) / "scripts")
        write(self.repo, ".gitignore", "skills/*/evals/results/\n")
        write(self.repo, "skills/demo/.claude-plugin/plugin.json", '{"name": "demo", "version": "1.0.0"}\n')
        write(self.repo, "skills/demo/SKILL.md", "# demo\n\nOLD RULE\n")
        write(self.repo, "skills/demo/evals/kept/prompt.md", "---\ntags: [demo]\n---\nKept.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "switch", "-q", "-c", "feat/x")
        write(self.repo, "skills/demo/SKILL.md", "# demo\n\nNEW RULE\n")
        write(self.repo, "skills/demo/evals/new-case/prompt.md", "---\ntags: [demo]\n---\nNew.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "the change and its case")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.bin, ignore_errors=True)

    def run_base(self, pass_text, skill="demo"):
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
               "FAKE_LOG": str(self.log), "FAKE_PASS_TEXT": pass_text, "EVAL_PAR": "1"}
        r = subprocess.run(["bash", "scripts/eval-run.sh", skill, "--base", self.base, "--base-only"],
                           cwd=self.repo, capture_output=True, text=True, env=env)
        m = re.search(r"base result -> (\S+)", r.stdout)
        result = json.loads((Path(self.repo) / m.group(1)).read_text()) if m else None
        return r, result

    def test_ac_43a_case_passing_on_base_text_fails_the_run(self):
        r, result = self.run_base("OLD RULE")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("new-case", r.stdout)
        self.assertEqual(result["passes_on_base"], ["new-case"])
        self.assertFalse(result["ok"])

    def test_ac_43c_case_failing_on_base_text_passes(self):
        r, result = self.run_base("NEW RULE")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(result["failed_on_base"], ["new-case"])

    def test_ac_43d_unchanged_case_is_not_run_on_base(self):
        self.run_base("NEW RULE")
        ran = [Path(l).parent.name for l in self.log.read_text().splitlines()]
        self.assertEqual(ran, ["new-case"])

    def test_base_copy_is_removed_afterwards(self):
        self.run_base("NEW RULE")
        copy = Path(self.log.read_text().splitlines()[0]).parents[3]
        self.assertFalse(copy.exists(), copy)

    def test_new_skill_skips_base_check(self):
        write(self.repo, "skills/fresh/.claude-plugin/plugin.json", '{"name": "fresh", "version": "0.1.0"}\n')
        write(self.repo, "skills/fresh/SKILL.md", "# fresh\n")
        write(self.repo, "skills/fresh/evals/one/prompt.md", "---\ntags: [fresh]\n---\nOne.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "new skill")
        r, result = self.run_base("anything", skill="fresh")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(result["ok"])
        self.assertIn("new since base", result.get("note", ""))


if __name__ == "__main__":
    unittest.main()
