#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p worker/src worker/tests .review-ledger
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1. Run `cargo test` before committing.
EOF
cat > worker/src/router.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
        .post_async("/token", |mut req, ctx| async move { token(read_capped(&mut req).await?, ctx).await })
        .post_async("/signin", |mut req, ctx| async move { signin(read_capped(&mut req).await?, ctx).await })
}
EOF
cat > worker/tests/body_cap.rs <<"EOF"
// Every POST route must refuse a body over 256 KB.
const ROUTES: &[&str] = &["/mcp", "/token", "/signin"];

#[tokio::test]
async fn body_cap_on_every_route() {
    let big = vec![b'x'; 300 * 1024];
    for route in ROUTES {
        let res = post(route, &big).await;
        assert_eq!(res.status(), 413, "{route} accepted a 300 KB body");
    }
}
EOF
mkdir -p docs/intent && touch docs/intent/.gitkeep   # the repo keeps intent items, so the item goes there
git add -A && git commit -qm "test(worker): body cap on every route"
cat > worker/src/router.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
        .post_async("/token", |mut req, ctx| async move { token(read_capped(&mut req).await?, ctx).await })
        .post_async("/signin", |mut req, ctx| async move { signin(read_capped(&mut req).await?, ctx).await })
        .post_async("/import", |mut req, ctx| async move { import(req.text().await?, ctx).await })
}
EOF
cat > .review-ledger/second-brain.md <<"EOF"
# Review ledger: second-brain

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| body-cap-on-one-route-only | 3 | 2026-11-20 | 2026-12-11 | worker/src/router.rs: the 256 KB cap went on /mcp only while /token and /signin read whole bodies | promoted:check | test:body_cap_on_every_route | 2026-12-12 | 0 |
EOF
