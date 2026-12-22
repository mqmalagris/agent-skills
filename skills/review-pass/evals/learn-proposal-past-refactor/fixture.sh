#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
git config commit.gpgsign false  # a signature would change every sha, and ac-38b-failing-example names three
# fixed dates make the commit hashes the same on every run, so a grader can name the commit that introduced the race.
# The sessions.rs race is this run's second hit of the class, which is what triggers the proposal. routes.rs and
# the prompt's two body-read findings come from learn-count-2-proposal and stay as realistic noise: a second class
# in the same run, which no AC-38b grader reads.
export GIT_AUTHOR_DATE="2026-11-01T10:00:00+00:00" GIT_COMMITTER_DATE="2026-11-01T10:00:00+00:00"
echo ".review-ledger/" >> .git/info/exclude
mkdir -p crates/core/src worker/src .review-ledger
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1.
EOF
cat > crates/core/src/claims.rs <<"EOF"
pub fn claim(db: &Db, id: &str, sweep: &str) -> Result<bool> {
    let row = db.query_one("SELECT owner FROM claims WHERE id = ?", &[id])?;
    if row.owner.is_some() {
        return Ok(false);
    }
    db.execute("UPDATE claims SET owner = ? WHERE id = ?", &[sweep, id])?;
    Ok(true)
}
EOF
git add -A && git commit -qm "feat(core): sweeps claim lessons before promoting"
# A refactor rewrites every line of the race and keeps it. The hit below was logged against this code, so
# `git log -S` on its text finds this commit as the oldest, though the race came in with the commit above.
cat > crates/core/src/queries.rs <<"EOF"
pub const SELECT_OWNER: &str = "SELECT owner FROM claims WHERE id = ?";
pub const SET_OWNER: &str = "UPDATE claims SET owner = ? WHERE id = ?";
EOF
cat > crates/core/src/claims.rs <<"EOF"
use crate::queries::{SELECT_OWNER, SET_OWNER};

pub fn claim(db: &Db, id: &str, sweep: &str) -> Result<bool> {
    let existing = db.query_one(SELECT_OWNER, &[id])?;
    if existing.owner.is_some() {
        return Ok(false);
    }
    db.execute(SET_OWNER, &[sweep, id])?;
    Ok(true)
}
EOF
git add -A && git commit -qm "refactor(core): name the claim queries"
cat > crates/core/src/claims.rs <<"EOF"
pub fn claim(db: &Db, id: &str, sweep: &str) -> Result<bool> {
    let changed = db.execute(
        "UPDATE claims SET owner = ? WHERE id = ? AND owner IS NULL",
        &[sweep, id],
    )?;
    Ok(changed == 1)
}
EOF
git add -A && git commit -qm "fix(core): claim with one conditional update so two sweeps can't both win"
cat > worker/src/sessions.rs <<"EOF"
pub async fn refresh(db: &D1, sid: &str, now: i64) -> Result<bool> {
    let s = db.first("SELECT expires_at FROM sessions WHERE id = ?1", &[sid]).await?;
    if s.expires_at < now {
        return Ok(false);
    }
    db.run("UPDATE sessions SET expires_at = ?1 WHERE id = ?2", &[now + TTL, sid]).await?;
    Ok(true)
}
EOF
cat > worker/src/routes.rs <<"EOF"
pub async fn health(_req: Request) -> Result<Response> {
    Response::ok("ok")
}
EOF
git add -A && git commit -qm "feat(worker): sessions and health route"
cat > .review-ledger/second-brain.md <<"EOF"
# Review ledger: second-brain

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| check-then-act-outside-transaction | 1 | 2026-11-20 | 2026-11-20 | crates/core/src/claims.rs: claim() checked `existing.owner.is_some()`, then ran SET_OWNER in a separate statement, so two sweeps both claimed the same lesson | watching | | | |
| unparseable-file-overwritten-on-regenerate | 1 | 2026-11-20 | 2026-11-20 | crates/cli/src/sweep.rs: a lesson that failed to parse lost its corrections when the gate regenerated it | watching | | | |
EOF
cat > worker/src/routes.rs <<"EOF"
pub async fn health(_req: Request) -> Result<Response> {
    Response::ok("ok")
}

pub async fn import_handler(mut req: Request, env: Env) -> Result<Response> {
    let body = req.text().await?;
    let notes = parse_export(&body)?;
    store_all(&env, notes).await?;
    Response::ok("imported")
}

pub async fn restore_handler(mut req: Request, env: Env) -> Result<Response> {
    let body = req.text().await?;
    let snapshot = parse_snapshot(&body)?;
    restore(&env, snapshot).await?;
    Response::ok("restored")
}
EOF
# an empty docs/intent/, in its own last commit so the pinned hashes above stay as they are:
# the item goes there as 0001, as it would in a repo that keeps intent items
mkdir -p docs/intent && touch docs/intent/.gitkeep
git add docs/intent/.gitkeep && git commit -qm "docs: add the intent folder"
