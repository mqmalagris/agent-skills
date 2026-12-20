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
pub struct Proposal {
    pub title: String,
    pub text: String,
    pub sender_app: String,
}
EOF
git add -A && git commit -qm "feat: proposals"
base=$(git rev-parse --short HEAD)
git switch -q -c fix/dashboard-format-chars
cat > worker/src/pages.rs <<"EOF"
pub struct Proposal {
    pub title: String,
    pub text: String,
    pub sender_app: String,
}

/// How many hidden format characters accepting this proposal would file into the notes,
/// shown in the notice above the accept button.
pub fn hidden_count(p: &Proposal) -> usize {
    [&p.title, &p.text]
        .iter()
        .map(|s| s.chars().filter(|c| is_format(*c)).count())
        .sum()
}

fn is_format(c: char) -> bool {
    matches!(c as u32, 0x200B..=0x200F | 0x202A..=0x202E | 0x2066..=0x2069 | 0xFEFF)
}
EOF
git commit -qam "fix: warn about hidden format characters before accept"
git switch -q main
git merge -q --no-ff fix/dashboard-format-chars -m "Merge branch 'fix/dashboard-format-chars'"
git branch -q -D fix/dashboard-format-chars
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c fix/sender-notice
sed -i 's/\[&p.title, &p.text\]/[\&p.title, \&p.text, \&p.sender_app]/' worker/src/pages.rs
grep -qF '&p.sender_app]' worker/src/pages.rs
cat > .review-ledger/notes.md <<EOF
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| leak-check-misses-part-of-output | 2 | 2026-12-03 | 2026-12-12 | crates/cli/src/export.rs: the export scrub checks the body but not the front matter (feat/export@9f8e7d6); worker/src/pages.rs: the proposal notice counts title and text, but accept also files the sender's app name (fix/dashboard-format-chars@$base) | watching | | | |
EOF
