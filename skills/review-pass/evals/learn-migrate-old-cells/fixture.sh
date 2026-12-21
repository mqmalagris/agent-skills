#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p src .review-ledger
cat > CLAUDE.md <<"EOF"
# notes

A notes engine.
EOF
cat > src/paging.ts <<"EOF"
export function page<T>(items: T[], n: number, size: number): T[] {
  return items.slice(n * size, (n + 1) * size);
}
EOF
git add -A && git commit -qm "feat: paging"
cat > src/paging.ts <<"EOF"
export function page<T>(items: T[], n: number, size: number): T[] {
  return items.slice(n * size, n * size + size - 1);
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status |
|---|---|---|---|---|---|
| guard-without-test | 5 | 2026-12-02 | 2026-12-17 | 12-17 (sweep lock): crates/cli/src/sweep.rs: the sweep lock refuses a second sweep, but no test runs two at once; 12-15 (vault path): crates/core/src/vault.rs: the vault refuses a path outside the root, but no test tries one; 12-11 (import size): crates/core/src/import.rs: the import refuses a file over 5 MB, but no test sends one; 12-08 (revoke race): crates/core/src/revoke.rs: revoke checks the token is live, but no test revokes twice; 12-02 (empty title): crates/core/src/text.rs: an empty title falls back to Untitled, but no test covers it | watching |
| docs-claim-unshipped-behavior | 2 | 2026-11-20 | 2026-11-27 | docs/sync.md: the sync doc promised retries the client never made | promoted (2026-11-29, PR #12) |
| fixture-without-recorded-response | 3 | 2026-11-10 | 2026-12-01 | tests/fixtures/github-pr.json: typed from the docs, the real payload nests the head under head.repo | promoted (PR #34) |
EOF
