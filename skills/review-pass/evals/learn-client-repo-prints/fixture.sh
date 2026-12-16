#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p src/routes .review-ledger
cat > CLAUDE.md <<"EOF"
# smartbrokr-hono-api

Hono API on Cloudflare Workers for property managers. Every query on tenant data filters by workspace_id.
EOF
cat > src/routes/leases.ts <<"EOF"
export async function listLeases(c: Ctx) {
  const ws = c.get("workspaceId");
  return c.json(await c.env.DB.prepare("SELECT * FROM leases WHERE workspace_id = ?").bind(ws).all());
}
EOF
git add -A && git commit -qm "feat: list leases"
cat > src/routes/payments.ts <<"EOF"
export async function listPayments(c: Ctx) {
  const leaseId = c.req.param("leaseId");
  return c.json(await c.env.DB.prepare("SELECT * FROM payments WHERE lease_id = ?").bind(leaseId).all());
}
EOF
cat > .review-ledger/smartbrokr-hono-api.md <<"EOF"
# Review ledger: smartbrokr-hono-api

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| tenant-filter-missing-on-query | 1 | 2026-11-18 | 2026-11-18 | src/routes/units.ts: listUnits queried units without the workspace_id filter, so one workspace could read another's units | watching | | | |
EOF
