#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p src .review-ledger
cat > CLAUDE.md <<"EOF"
# notes

A notes engine.
EOF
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
cat > src/upload.ts <<"EOF"
const MAX_BYTES = 10 * 1024 * 1024;

export function accept(bytes: Uint8Array): Uint8Array {
  if (bytes.length > MAX_BYTES) {
    throw new RangeError("upload over 10 MB");
  }
  return bytes;
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| guard-without-test | 5 | 2026-12-02 | 2026-12-17 | 12-17 (sweep lock): crates/cli/src/sweep.rs: the sweep lock refuses a second sweep, but no test runs two at once; 12-15 (vault path): crates/core/src/vault.rs: the vault refuses a path outside the root, but no test tries one; 12-11 (import size): crates/core/src/import.rs: the import refuses a file over 5 MB, but no test sends one; 12-08 (revoke race): crates/core/src/revoke.rs: revoke checks the token is live, but no test revokes twice; 12-02 (empty title): crates/core/src/text.rs: an empty title falls back to Untitled, but no test covers it | watching | | | |
EOF
