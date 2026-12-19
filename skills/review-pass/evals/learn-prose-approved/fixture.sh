#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p src tests/fixtures .review-ledger
cat > CLAUDE.md <<"EOF"
# brevobc

Middleware between BigCommerce webhooks and Brevo.
EOF
cat > src/webhook.ts <<"EOF"
export function orderEmail(payload: any) {
  return { to: payload.data.customer.email, orderId: payload.data.id };
}
EOF
cat > tests/fixtures/order-created.json <<"EOF"
{ "scope": "store/order/created", "data": { "type": "order", "id": 101, "customer": { "email": "a@example.com" } } }
EOF
git add -A && git commit -qm "feat: order created email"
cat > tests/fixtures/cart-abandoned.json <<"EOF"
{ "scope": "store/cart/abandoned", "cart_id": "c-77", "email": "b@example.com" }
EOF
cat > .review-ledger/brevobc.md <<"EOF"
# Review ledger: brevobc

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| fixture-shape-without-recorded-evidence | 1 | 2026-11-12 | 2026-11-12 | tests/fixtures/order-created.json: written from the docs page, while the real webhook nests the customer under data.customer | watching | | | |
EOF
