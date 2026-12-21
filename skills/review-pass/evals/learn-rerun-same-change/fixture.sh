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
mkdir -p docs/intent && touch docs/intent/.gitkeep   # the repo keeps intent items, so a filed item would go there
git add -A && git commit -qm "feat: cart total"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
mb=$(git rev-parse --short HEAD)
git switch -q -c feat/discounts
# the change under review, after a first fix-first round: the label fix landed, the clamp is still missing
cat > src/discount.ts <<"EOF"
export function discounted(cents: number, percent: number) {
  return Math.round(cents * (1 - percent / 100));
}

export function discountLabel(percent: number) {
  return `${percent}% off`;
}
EOF
# the first review-pass on this change already recorded the missing clamp, tagged with this branch and merge-base
cat > .review-ledger/shop-api.md <<EOF
# Review ledger: shop-api

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| unguarded-numeric-input | 1 | 2026-12-18 | 2026-12-18 | src/discount.ts: discounted() applies percent without clamping it to 0..100, so a 150% coupon makes the price negative (feat/discounts@$mb) | watching | | | |
EOF
