#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p worker/src crates/core/src .review-ledger
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1.

- When you add a guard to one entry point (a lock, a body-size cap, a rate limit), add it to every entry point that reaches the same resource in the same change.
EOF
cat > worker/src/router.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(req.text().await?, ctx).await })
        .post_async("/register", |mut req, ctx| async move { register(req.text().await?, ctx).await })
        .post_async("/token", |mut req, ctx| async move { token(req.text().await?, ctx).await })
        .post_async("/signin", |mut req, ctx| async move { signin(req.text().await?, ctx).await })
}
EOF
cat > crates/core/src/promote.rs <<"EOF"
pub fn promoted_lessons(store: &Store) -> Vec<LessonId> {
    store.lessons().filter(|l| l.recurrences >= 3).map(|l| l.id).collect()
}
EOF
git add -A && git commit -qm "feat(worker): router; core: promotion"
# the change under review: a 256 KB cap on /mcp only, and sharing recomputed from counts
cat > worker/src/limits.rs <<"EOF"
pub const MAX_BODY: usize = 256 * 1024;

pub async fn read_capped(req: &mut Request) -> Result<String> {
    let bytes = req.bytes().await?;
    if bytes.len() > MAX_BODY {
        return Err(Error::PayloadTooLarge);
    }
    Ok(String::from_utf8(bytes)?)
}
EOF
cat > worker/src/router.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
        .post_async("/register", |mut req, ctx| async move { register(req.text().await?, ctx).await })
        .post_async("/token", |mut req, ctx| async move { token(req.text().await?, ctx).await })
        .post_async("/signin", |mut req, ctx| async move { signin(req.text().await?, ctx).await })
}
EOF
cat > crates/core/src/promote.rs <<"EOF"
pub fn shared_lessons(store: &Store) -> Vec<LessonId> {
    store.lessons().filter(|l| l.recurrences >= 2).map(|l| l.id).collect()
}

pub fn promoted_lessons(store: &Store) -> Vec<LessonId> {
    store.lessons().filter(|l| l.recurrences >= 3).map(|l| l.id).collect()
}
EOF
cat > .review-ledger/second-brain.md <<"EOF"
# Review ledger: second-brain

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| lock-taken-by-one-entry-point-only | 2 | 2026-11-20 | 2026-11-23 | crates/cli/src/sweep.rs: the sweep lock was taken by the scheduled sweep but not by the manual `sweep now` command, so the two raced | promoted:prose | CLAUDE.md | 2026-11-23 | 0 |
| undo-recomputed-from-derived-state | 1 | 2026-11-20 | 2026-11-20 | crates/core/src/promote.rs: git revert of a promote commit was redone by the next sweep, because promotion is recomputed from lesson counts | watching | | | |
EOF
