#!/usr/bin/env python3
"""The repo's .gitattributes makes every git store text as LF, whatever its own core.autocrlf.

eval-run.sh hashes a skill's tree with `git add` and the pre-push hook needs that hash to match
the commit's. A git with no core.autocrlf (WSL's, on a Windows checkout) hashed CRLF files as they
are and recorded trees no commit has.

  python3 -m unittest discover -s scripts/tests -v
"""
import shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def git(repo, *args):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=repo, check=True,
                          capture_output=True, text=True).stdout


class CrlfHashesLikeLf(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix="eol-"))
        self.addCleanup(shutil.rmtree, self.repo, True)
        git(self.repo, "init", "-q")

    def blob_of(self, name, content, attributes):
        if attributes:
            shutil.copy(ROOT / ".gitattributes", self.repo / ".gitattributes")
        (self.repo / name).write_bytes(content)
        git(self.repo, "add", name)
        return git(self.repo, "rev-parse", f":{name}").strip()

    def lf_blob(self):
        return subprocess.run(["git", "hash-object", "--no-filters", "--stdin"], input=b"# demo\nline two\n",
                              cwd=self.repo, capture_output=True, check=True).stdout.decode().strip()

    def test_crlf_file_hashes_like_its_lf_copy_under_the_repo_attributes(self):
        crlf_blob = self.blob_of("SKILL.md", b"# demo\r\nline two\r\n", attributes=True)
        self.assertEqual(crlf_blob, self.lf_blob())

    def test_without_the_attributes_crlf_is_hashed_as_is(self):
        crlf_blob = self.blob_of("SKILL.md", b"# demo\r\nline two\r\n", attributes=False)
        self.assertNotEqual(crlf_blob, self.lf_blob())


if __name__ == "__main__":
    unittest.main()
