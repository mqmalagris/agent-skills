#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p src .review-ledger
cat > CLAUDE.md <<"EOF"
# shop-api

Small HTTP API for the shop.
EOF
cat > src/cart.ts <<"EOF"
export function total(items: { price: number; qty: number }[]) {
  return items.reduce((s, i) => s + i.price * Math.max(0, i.qty), 0);
}
EOF
git add -A && git commit -qm "feat: cart total"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/discounts
cat > src/discount.ts <<"EOF"
export function discounted(cents: number, percent: number) {
  return Math.round(cents * (1 - percent / 100));
}
EOF
git add -A && git commit -qm "feat: percentage discounts"
cat > src/discount.ts <<"EOF"
export function discounted(cents: number, percent: number) {
  const p = Math.min(100, Math.max(0, percent));
  return Math.round(cents * (1 - p / 100));
}
EOF
cat > .review-ledger/shop-api.md <<"EOF"
# Review ledger: shop-api

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| unguarded-numeric-input | 1 | 2026-11-30 | 2026-11-30 | src/tax.ts: the tax rate was applied without clamping, so a negative rate from the admin form lowered the total | watching | | | |
EOF
