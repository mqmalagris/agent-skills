#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p worker/src .review-ledger
at() { export GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1"; }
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
at 2026-12-10T10:00:00
git add -A && git commit -qm "feat: dashboard pages"
git tag review-base
git switch -q -c fix/dashboard-format-chars
cat > worker/src/pages.rs <<"EOF"
/// Render a note's title for the dashboard. A title over 200 characters is refused,
/// so one note can't push the page apart.
pub fn show_title(title: &str) -> Option<String> {
    if title.chars().count() > 200 {
        return None;
    }
    Some(escape(&visible(title)))
}

/// Format characters (zero-width, bidi controls) show as "?", and each one links to the
/// page that shows what was hidden.
pub fn visible(text: &str) -> String {
    text.chars().map(|c| if is_format(c) { '?' } else { c }).collect()
}

fn is_format(c: char) -> bool {
    matches!(c as u32, 0x200B..=0x200F | 0x202A..=0x202E | 0x2066..=0x2069 | 0xFEFF)
}

/// Escape text for the page.
pub fn escape(text: &str) -> String {
    text.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
}
EOF
at 2026-12-12T15:00:00
git commit -qam "fix: show format characters as ?"
git switch -q main
# a second change to the same file merges inside the reviewed branch's lifetime, so a hit dated 12-12 can't be pinned to one change
git switch -q -c feat/note-footer
cat >> worker/src/pages.rs <<"EOF"

/// The dashboard footer: a link to the docs page.
pub fn footer() -> String {
    String::from("<a href=\"/docs\">docs</a>")
}
EOF
at 2026-12-11T10:00:00
git commit -qam "feat: dashboard footer"
git switch -q main
at 2026-12-12T18:00:00
git merge -q --no-ff feat/note-footer -m "Merge branch 'feat/note-footer'"
git branch -q -D feat/note-footer
git tag review-from
at 2026-12-13T09:00:00
git merge -q --no-ff fix/dashboard-format-chars -m "Merge branch 'fix/dashboard-format-chars'"
git branch -q -D fix/dashboard-format-chars
git tag review-head
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| docs-claim-unshipped-behavior | 1 | 2026-12-12 | 2026-12-12 | 12-12 (dashboard pages): worker/src/pages.rs: a doc comment promises a link the page doesn't have | watching | | | |
EOF
