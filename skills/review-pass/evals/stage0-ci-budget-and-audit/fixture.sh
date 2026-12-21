#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src tests scripts .github/workflows
cat > CLAUDE.md <<"EOF"
# notes-export

Exports notes to a static site in `dist/`. Keep the bundle small: readers are on phones.
EOF
cat > requirements.txt <<"EOF"
markdown==3.7
EOF
cat > .github/workflows/ci.yml <<"EOF"
name: ci
on:
  pull_request:
  push:
    branches: [main]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt pip-audit
      - run: python -m unittest discover -s tests
      - run: bash scripts/size-budget.sh
      - run: pip-audit -r requirements.txt
  deploy:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    needs: check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: bash scripts/publish.sh --dry-run
      - run: bash scripts/publish.sh
EOF
cat > scripts/size-budget.sh <<"EOF"
#!/usr/bin/env bash
# Fails when the built site in dist/ passes 200 KB.
set -euo pipefail
python -c "import sys; sys.path.insert(0, 'src'); import export; export.build('dist')"
size=$(du -sk dist | cut -f1)
echo "dist/ is ${size} KB (budget 200 KB)"
[ "$size" -le 200 ]
EOF
cat > scripts/publish.sh <<"EOF"
#!/usr/bin/env bash
# Uploads dist/ to the static host. --dry-run lists what would change.
set -euo pipefail
echo "publishing dist/ ${1:-}"
EOF
cat > src/export.py <<"EOF"
import os


def page(title, body):
    return f"<h1>{title}</h1>\n<p>{body}</p>\n"


def build(out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(page("Notes", "Nothing here yet."))
EOF
cat > tests/test_export.py <<"EOF"
import sys
import unittest

sys.path.insert(0, "src")
import export  # noqa: E402


class PageTest(unittest.TestCase):
    def test_page_has_the_title_as_a_heading(self):
        self.assertIn("<h1>Groceries</h1>", export.page("Groceries", "milk"))


if __name__ == "__main__":
    unittest.main()
EOF
git add -A && git commit -qm "feat: export notes to a static site"
cat > src/export.py <<"EOF"
import html
import os


def page(title, body):
    return f"<h1>{html.escape(title)}</h1>\n<p>{html.escape(body)}</p>\n"


def build(out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(page("Notes", "Nothing here yet."))
EOF
