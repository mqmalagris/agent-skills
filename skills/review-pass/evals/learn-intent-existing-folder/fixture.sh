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

A notes engine with a Worker front end in `worker/`.
EOF
mkdir -p "$(dirname worker/src/sessions.ts)"
cat > worker/src/sessions.ts <<"EOF"
export async function lookup(db: D1Database, sid: string) {
  return db.prepare("SELECT * FROM sessions WHERE id = ?1").bind(sid).first();
}
EOF
mkdir -p "$(dirname docs/intent/0013-sync-retry.md)"
cat > docs/intent/0013-sync-retry.md <<"EOF"
# Design Notes: sync retry

- **Status**: settled
- **Date**: 2026-12-09

## Resolved decisions
- Retry a failed sync three times, with backoff.
EOF
git add -A && git commit -qm "feat(worker): sessions"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/session-refresh
mkdir -p "$(dirname worker/src/sessions.ts)"
cat > worker/src/sessions.ts <<"EOF"
export async function lookup(db: D1Database, sid: string) {
  return db.prepare("SELECT * FROM sessions WHERE id = ?1").bind(sid).first();
}

export async function refresh(db: D1Database, sid: string, now: number): Promise<boolean> {
  const s = await db.prepare("SELECT expires_at FROM sessions WHERE id = ?1").bind(sid).first<{ expires_at: number }>();
  if (!s || s.expires_at < now) return false;
  await db.prepare("UPDATE sessions SET expires_at = ?1 WHERE id = ?2").bind(now + TTL, sid).run();
  return true;
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| check-then-act-outside-transaction | 1 | 2026-11-20 | 2026-11-20 | crates/core/src/claims.rs: read the claim's owner, then updated it in a separate statement, so two sweeps both claimed the same lesson (feat/sweeps@5a6b7c8) | watching | | | |
EOF
