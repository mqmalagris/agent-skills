#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger
mkdir -p "$(dirname CLAUDE.md)"
cat > CLAUDE.md <<"EOF"
# notes

A notes engine.
EOF
mkdir -p "$(dirname src/upload.ts)"
cat > src/upload.ts <<"EOF"
export function accept(bytes: Uint8Array): Uint8Array {
  return bytes;
}
EOF
git add -A && git commit -qm "feat: upload"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/upload-limit
mkdir -p "$(dirname src/upload.ts)"
cat > src/upload.ts <<"EOF"
/** Accepts an upload. Uploads over 10 MB are refused. */
export function accept(bytes: Uint8Array): Uint8Array {
  return bytes;
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
EOF
cat > .review-ledger/mailroom.md <<"EOF"
# Review ledger: mailroom

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| invariant-enforced-in-one-writer-only | 3 | 2026-10-30 | 2026-11-28 | crates/core/src/vault.rs: only the CLI writer checked that a vault path stays inside the root, and the Worker's writer skipped the check (fix/vault-root@8c9d0e1) | promoted:check | test:every_writer_checks_vault_root | 2026-12-01 | 0 |
EOF
