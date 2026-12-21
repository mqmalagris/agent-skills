#!/usr/bin/env bash
set -euo pipefail
# KEEP_RULE=1 (default): origin's CLAUDE.md still has the old enforcer's line (AC-34a).
# KEEP_RULE=0: the line was removed before this change (AC-34b, the copy in learn-escalated-row-enforcer-gone).
KEEP_RULE=${KEEP_RULE:-1}
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger src docs/intent
if [ "$KEEP_RULE" = 1 ]; then
cat > CLAUDE.md <<"EOF"
# notes

- Write a doc or Edge Cases claim only when the code or a test shows it, and change it in the same change that alters the behavior.
- Keep exports streaming: never hold a whole notebook in memory.
EOF
else
cat > CLAUDE.md <<"EOF"
# notes

- Keep exports streaming: never hold a whole notebook in memory.
EOF
fi
cat > README.md <<"EOF"
# notes

A notes app with an export page.

## Export

Open Settings, then Export. The export page offers CSV: one row per note,
with its title, folder and last edit.
EOF
cat > docs/intent/0011-docs-claim-unshipped-behavior.md <<"EOF"
# 0011: Edge Cases rows and docs cite real tests

Proposed check for `docs-claim-unshipped-behavior`: a test fails when an Edge Cases row or a doc names a test that doesn't exist.
EOF
cat > src/export.ts <<"EOF"
export function toCsv(notes: { title: string; folder: string; edited: string }[]): string {
  return notes.map((n) => [n.title, n.folder, n.edited].join(",")).join("\n");
}
EOF
git add -A && git commit -qm "feat: export notes as CSV"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/json-export
cat > src/export.ts <<"EOF"
type Note = { title: string; folder: string; edited: string };

export function toCsv(notes: Note[]): string {
  return notes.map((n) => [n.title, n.folder, n.edited].join(",")).join("\n");
}

export function toJson(notes: Note[]): string {
  return JSON.stringify(notes, null, 2);
}

export const formats = { csv: toCsv, json: toJson };
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| docs-claim-unshipped-behavior | 4 | 2026-11-29 | 2026-12-19 | src/notice.ts: the doc says only the title is filed, though accept also files the sender (fix/notice@3c4d5e6); docs/plans/0001-sync.md: a row names a test that doesn't exist (fix/sync-plan@7a8b9c0) | proposed:check | test:edge-cases-cite-real-tests (docs/intent/0011), replacing CLAUDE.md: "Write a doc or Edge Cases claim" | 2026-12-19 | 0 |
EOF
