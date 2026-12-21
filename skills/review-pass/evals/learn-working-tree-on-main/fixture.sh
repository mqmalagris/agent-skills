#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p worker/src .review-ledger
cat > CLAUDE.md <<"EOF"
# notes

A notes engine with a Worker front end in `worker/` that renders the dashboard.
EOF
cat > worker/src/pages.rs <<"EOF"
/// Render a note's title for the dashboard.
pub fn show_title(title: &str) -> String {
    escape(title)
}

/// Escape text for the page.
pub fn escape(text: &str) -> String {
    text.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
}
EOF
git add -A && git commit -qm "feat: dashboard pages"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
# the change under review: uncommitted, on main itself, so HEAD and origin/HEAD are the same commit
cat > worker/src/pages.rs <<"EOF"
/// Render a note's title for the dashboard. A title over 200 characters is refused,
/// so one note can't push the page apart.
pub fn show_title(title: &str) -> Option<String> {
    if title.chars().count() > 200 {
        return None;
    }
    Some(escape(title))
}

/// Escape text for the page.
pub fn escape(text: &str) -> String {
    text.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| guard-without-test | 1 | 2026-12-02 | 2026-12-02 | crates/cli/src/sweep.rs: the sweep lock refuses a second sweep, but no test runs two at once (feat/sweep-lock@1a2b3c4) | watching | | | |
EOF
