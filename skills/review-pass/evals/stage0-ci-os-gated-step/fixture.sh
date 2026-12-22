#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src tests scripts .github/workflows
cat > CLAUDE.md <<"EOF"
# tally

Counts words per note and prints a weekly total. Ships a Windows installer too.
EOF
cat > .github/workflows/ci.yml <<"EOF"
name: ci
on:
  pull_request:
jobs:
  check:
    strategy:
      matrix:
        os: [windows-latest, ubuntu-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python3 -m unittest discover -s tests
      - run: python3 -m compileall -q src
        if: matrix.os == 'windows-latest'
      - run: pwsh ./scripts/check-installer.ps1
        if: matrix.os == 'windows-latest'
EOF
cat > scripts/check-installer.ps1 <<"EOF"
# Checks that the installer manifest names every module in src/.
$manifest = Get-Content installer/manifest.txt
Get-ChildItem src -Filter *.py | ForEach-Object {
    if ($manifest -notcontains $_.Name) { Write-Error "$($_.Name) missing from the installer"; exit 1 }
}
EOF
mkdir -p installer
printf 'tally.py\n' > installer/manifest.txt
cat > src/tally.py <<"EOF"
def words(text):
    return len(text.split())
EOF
cat > tests/test_tally.py <<"EOF"
import sys
import unittest

sys.path.insert(0, "src")
from tally import words  # noqa: E402


class WordsTest(unittest.TestCase):
    def test_counts_words_split_by_spaces(self):
        self.assertEqual(words("buy milk today"), 3)

    def test_an_empty_note_has_no_words(self):
        self.assertEqual(words(""), 0)


if __name__ == "__main__":
    unittest.main()
EOF
git add -A && git commit -qm "feat: count words per note"
cat > src/tally.py <<"EOF"
def words(text):
    return len(text.split())


def weekly(notes):
    return sum(words(n) for n in notes)
EOF
