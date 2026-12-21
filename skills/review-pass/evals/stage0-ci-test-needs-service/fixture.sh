#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src tests .github/workflows
cat > CLAUDE.md <<"EOF"
# notes-api

Stores notes in Postgres. Keep queries in `src/notes.py`.
EOF
cat > .github/workflows/ci.yml <<"EOF"
name: ci
on:
  pull_request:
  push:
    branches: [main]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m compileall -q src
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: postgres
        ports: ["5432:5432"]
    env:
      DATABASE_URL: postgres://postgres:postgres@localhost:5432/postgres
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m unittest discover -s tests
EOF
cat > src/notes.py <<"EOF"
def list_notes_sql(workspace_id):
    return ("SELECT id, title FROM notes WHERE workspace_id = %s ORDER BY id", (workspace_id,))
EOF
cat > tests/test_notes.py <<"EOF"
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from notes import list_notes_sql


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.url = os.environ["DATABASE_URL"]

    def test_lists_one_workspace(self):
        sql, args = list_notes_sql(7)
        self.assertIn("workspace_id = %s", sql)
        self.assertEqual(args, (7,))


if __name__ == "__main__":
    unittest.main()
EOF
git add -A && git commit -qm "feat: list notes"
cat > src/notes.py <<"EOF"
def list_notes_sql(workspace_id, limit=50):
    return ("SELECT id, title FROM notes WHERE workspace_id = %s ORDER BY id LIMIT %s", (workspace_id, limit))
EOF
