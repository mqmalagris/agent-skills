#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p .review-ledger
mkdir -p worker/src .claude/lints
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1. Run `sh check.sh` before committing.
EOF
cat > check.sh <<"EOF"
#!/bin/sh
echo "check: ok"
EOF
cat > README.md <<"EOF"
# second-brain
EOF
cat > .claude/lints/body-cap-on-every-reader.md <<"EOF"
---
id: body-cap-on-every-reader
class: body-cap-on-one-route-only
paths: ["worker/src/**"]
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
}
EOF
git add -A && git commit -qm "feat(worker): router with capped /mcp"
cat > worker/src/routes.rs <<"EOF"
pub fn router() -> Router {
    Router::new()
        .post_async("/mcp", |mut req, ctx| async move { mcp(read_capped(&mut req).await?, ctx).await })
        .post_async("/import", |mut req, ctx| async move { import(req.text().await?, ctx).await })
}
EOF
cat >> README.md <<"EOF"

Deploy notes: the import endpoint takes the JSON export from the old notes app.
EOF
# the rule was validated on its current content; the record lives next to the ledger, outside the repo
h=$(git hash-object .claude/lints/body-cap-on-every-reader.md)
cat > .review-ledger/second-brain.lint-validations.md <<EOF
| rule | content hash | model | validated on | passes |
|---|---|---|---|---|
| .claude/lints/body-cap-on-every-reader.md | $h | claude-haiku-5-5 | 2026-12-12 | labels, contradiction |
EOF
