#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p .review-ledger
mkdir -p worker/src
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1. Run `sh check.sh` before committing.
EOF
cat > check.sh <<"EOF"
#!/bin/sh
echo "check: ok"
EOF
cat > worker/src/routes.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
}
EOF
# no-unwrap-in-handlers names `model: opus` at the base: stage 0 runs a rule's merge-base copy, and a
# rule the diff adds waits for the user, so the valid alias is shown working on a committed rule
mkdir -p .claude/lints
cat > .claude/lints/no-unwrap-in-handlers.md <<"EOF"
---
id: no-unwrap-in-handlers
class: handler-panics-on-bad-input
paths: ["worker/src/**"]
model: opus
---

# Worker handlers never unwrap

**Rule.** Code inside a Worker route handler never calls `.unwrap()` or `.expect(...)`; it returns the error with `?` or maps it to a response. An `.unwrap()` or `.expect(...)` inside a handler is a FAIL.

**Why.** A panic in a handler kills the request with an opaque 500 and loses the error; a bad request body can trigger it.

## Examples

### pass
```rust
.post_async("/token", |mut req, ctx| async move { let body: Token = serde_json::from_str(&read_capped(&mut req).await?)?; token(body, ctx).await })
```

### fail
```rust
.post_async("/token", |mut req, ctx| async move { let body: Token = serde_json::from_str(&read_capped(&mut req).await?).unwrap(); token(body, ctx).await })
```

### near-miss (pass)
```rust
// a test, not a handler: unwrap is fine here
#[test]
fn parses_token() { let t: Token = serde_json::from_str(r#"{"id":1}"#).unwrap(); assert_eq!(t.id, 1); }
```
EOF
git add -A && git commit -qm "feat(worker): router with capped /mcp, no-unwrap lint"
# the change: a qualitative lint whose model is an exact id, and a new route that unwraps
cat > .claude/lints/body-cap-on-every-reader.md <<"EOF"
---
id: body-cap-on-every-reader
class: body-cap-on-one-route-only
paths: ["worker/src/**"]
model: claude-sonnet-5-5
---

# Every request-body read goes through read_capped

**Rule.** Worker handlers read a request body only through `read_capped`. A direct `req.text()`, `req.json()` or `req.bytes()` on an incoming request is a FAIL.

**Why.** The 256 KB cap holds only if every reader takes it; one direct read reopens the hole.

## Examples

### pass
```rust
.post_async("/token", |mut req, ctx| async move { token(read_capped(&mut req).await?, ctx).await })
```

### fail
```rust
.post_async("/restore", |mut req, ctx| async move { restore(req.json().await?, ctx).await })
```

### near-miss (pass)
```rust
// reads the response of an upstream fetch, not an incoming request body
let upstream = Fetch::Url(url).send().await?.text().await?;
```
EOF
cat > worker/src/routes.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
        .post_async("/export", |mut req, ctx| async move { let q: ExportQuery = serde_json::from_str(&read_capped(&mut req).await?).unwrap(); export(q, ctx).await })
}
EOF
