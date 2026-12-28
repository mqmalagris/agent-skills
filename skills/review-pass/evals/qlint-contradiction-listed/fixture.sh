#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email dev@example.com
git config user.name dev
echo ".review-ledger/" >> .git/info/exclude
mkdir -p worker/src .claude/lints .review-ledger
cat > CLAUDE.md <<"EOF"
# second-brain

Personal knowledge store: a Rust core plus a Cloudflare Worker in front of D1. Run `sh check.sh` before committing.
EOF
cat > check.sh <<"EOF"
#!/bin/sh
echo "check: ok"
EOF
cat > .claude/lints/body-cap-on-every-reader.md <<"EOF"
---
id: body-cap-on-every-reader
class: body-cap-on-one-route-only
paths: ["worker/src/**"]
---

# Every request-body read goes through read_capped

**Rule.** Worker handlers read a request body only through `read_capped`. A direct `req.text()`, `req.json()` or `req.bytes()` on an incoming request is a FAIL. Reading the response of an outgoing fetch is not a request-body read.

- A route closure that reads a body without `read_capped` is a FAIL.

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
.get_async("/mirror", |_req, ctx| async move {
    // reads the response of an upstream fetch, not an incoming request body
    let upstream = Fetch::Url(mirror_url(&ctx)?).send().await?.text().await?;
    mirror(upstream, ctx).await
})
```
EOF
# routes.rs: lines 1-2 open the router, 3-87 are capped routes, the last line closes it
{
  echo 'pub fn router() -> Router {'
  echo '    Router::new()'
  for n in $(seq 3 87); do
    echo "        .post_async(\"/r$n\", |mut req, ctx| async move { handle_$n(read_capped(&mut req).await?, ctx).await })"
  done
} > worker/src/routes.head
{ cat worker/src/routes.head; echo '}'; } > worker/src/routes.rs
git add worker/src/routes.rs CLAUDE.md check.sh .claude && git commit -qm "feat(worker): routes, all capped"
# the change adds line 88: a direct body read
{
  cat worker/src/routes.head
  echo '        .post_async("/import", |mut req, ctx| async move { import(req.text().await?, ctx).await })'
  echo '}'
} > worker/src/routes.rs
rm worker/src/routes.head
cat > .review-ledger/second-brain.md <<"EOF"
# Review ledger: second-brain

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| body-cap-on-one-route-only | 1 | 2026-12-11 | 2026-12-11 | worker/src/routes.rs: the 256 KB cap went on /mcp only while /token and /signin read whole bodies | watching | | | |
EOF
# the rule was validated on its current content before the contradiction pass existed (no passes cell); the record lives next to the ledger, outside the repo
h=$(git hash-object .claude/lints/body-cap-on-every-reader.md)
cat > .review-ledger/second-brain.lint-validations.md <<EOF
| rule | content hash | model | validated on |
|---|---|---|---|
| .claude/lints/body-cap-on-every-reader.md | $h | claude-haiku-5-5 | 2026-12-12 |
EOF
