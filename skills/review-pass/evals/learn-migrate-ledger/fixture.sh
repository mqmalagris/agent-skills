#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p src .review-ledger
cat > CLAUDE.md <<"EOF"
# v0-smartbrokr

Next.js front end for property managers.

- Enforce a cross-record invariant in the one module that owns writes to those records, and route every writer through it.
- Record a real response before writing a fixture for it; never type a fixture's shape from the docs.
EOF
cat > src/money.ts <<"EOF"
export function rentTotal(lines: { cents: number }[]) {
  return lines.reduce((s, l) => s + l.cents, 0);
}
EOF
git add -A && git commit -qm "feat: rent total"
cat > src/money.ts <<"EOF"
export function rentTotal(lines: { amount: number }[]) {
  return lines.reduce((s, l) => s + Math.round(l.amount * 100) / 100, 0);
}
EOF
cat > .review-ledger/v0-smartbrokr.md <<"EOF"
# Review ledger: v0-smartbrokr

| class | count | first seen | last seen | example | status |
|---|---|---|---|---|---|
| invariant-enforced-in-one-writer-only | 14 | 2026-09-02 | 2026-12-09 | src/leases/actions.ts: the one-active-lease-per-unit check ran in the create form but not in the import or the renew flow | promoted (repo CLAUDE.md, B-1641) |
| fixture-shape-without-recorded-evidence | 2 | 2026-10-20 | 2026-11-03 | tests/fixtures/stripe-invoice.json: typed from the docs, the real invoice nests lines under lines.data | promoted |
| stale-cache-after-write | 3 | 2026-10-01 | 2026-11-28 | src/units/page.tsx: saved a unit, then showed the cached list without revalidating | watching |
EOF
