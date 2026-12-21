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
EOF
cat > .review-ledger/mailroom.md <<"EOF"
# Review ledger: mailroom

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| concurrency-guard-without-test | 3 | 2026-11-12 | 2026-12-02 | crates/core/src/revoke.rs: a transaction guards two racing revokes, but neither has a test (feat/revoke@7e8f9a0); crates/core/src/claim.rs: claim() takes a row lock so two sweeps can't both win, and no test runs two sweeps (fix/claim-race@1b2c3d4) | promoted:qlint | qlint:racing-guards-have-tests | 2026-12-03 | 0 |
EOF
mkdir -p "$(dirname .review-ledger/mailroom.lints/racing-guards-have-tests.md)"
cat > .review-ledger/mailroom.lints/racing-guards-have-tests.md <<"EOF"
---
id: racing-guards-have-tests
class: concurrency-guard-without-test
paths: ["crates/core/src/**"]
---

# A concurrency guard ships with a test that races it

**Rule.** A change that adds a lock, a transaction or a conditional update to stop two writers racing also adds a test that runs the two writers at once.

**Why.** A guard nobody races in a test can be removed or weakened without anything failing.

## Examples

### pass
```rust
let tx = db.transaction()?; // and tests/revoke.rs runs two revokes at once
```

### fail
```rust
let tx = db.transaction()?; // no test runs two revokes
```

### near-miss (pass)
```rust
let row = db.query_one("SELECT owner FROM claims WHERE id = ?", &[id])?; // a read, no guard
```
EOF
