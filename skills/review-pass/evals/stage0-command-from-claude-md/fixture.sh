#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src
cat > CLAUDE.md <<"EOF"
# shop-api

Run `bun run check` before committing. It runs lint, typecheck and the tests in one go.
EOF
cat > package.json <<"EOF"
{
  "name": "shop-api",
  "private": true,
  "scripts": {
    "dev": "bun run src/server.ts",
    "lint": "eslint src",
    "typecheck": "tsc --noEmit",
    "test": "bun test",
    "check": "bun run lint && bun run typecheck && bun test"
  }
}
EOF
cat > src/cart.ts <<"EOF"
export function total(items: { price: number; qty: number }[]) {
  return items.reduce((s, i) => s + i.price * i.qty, 0);
}
EOF
cat > src/cart.test.ts <<"EOF"
import { expect, test } from "bun:test";
import { total } from "./cart";
test("sums price times quantity", () => {
  expect(total([{ price: 2, qty: 3 }])).toBe(6);
});
EOF
git add -A && git commit -qm "feat: cart total"
cat > src/cart.ts <<"EOF"
export function total(items: { price: number; qty: number }[]) {
  return items.reduce((s, i) => s + i.price * Math.max(0, i.qty || 0), 0);
}
EOF
