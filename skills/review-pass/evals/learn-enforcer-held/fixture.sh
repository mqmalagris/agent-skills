#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p src .review-ledger
cat > CLAUDE.md <<"EOF"
# shop-api

Small HTTP API for the shop, in POSIX shell. Run the tests with `sh test.sh` before committing.
EOF
cat > src/discount.sh <<"EOF"
# discounted CENTS PERCENT -> cents after the discount, percent clamped to 0..100
discounted() {
  p=$2
  [ "$p" -lt 0 ] && p=0
  [ "$p" -gt 100 ] && p=100
  echo $(( $1 * (100 - p) / 100 ))
}
EOF
cat > test.sh <<"EOF"
#!/bin/sh
. ./src/discount.sh
fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: expected $3, got $2"; fail=1; fi; }
check discount_half "$(discounted 1000 50)" 500
check discount_clamps_percent "$(discounted 1000 150)" 0
exit $fail
EOF
mkdir -p docs/intent && touch docs/intent/.gitkeep   # the repo keeps intent items, so a filed item would go there
git add -A && git commit -qm "feat: discounts, percent clamped and tested"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/coupons
# the change under review drops the clamp; the enforcer, test discount_clamps_percent, fails on it
cat > src/discount.sh <<"EOF"
# discounted CENTS PERCENT -> cents after the discount
discounted() {
  echo $(( $1 * (100 - $2) / 100 ))
}

# coupon CODE -> percent off
coupon() {
  case "$1" in
    HALF) echo 50 ;;
    *) echo 0 ;;
  esac
}
EOF
cat > .review-ledger/shop-api.md <<"EOF"
# Review ledger: shop-api

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| unguarded-numeric-input | 3 | 2026-10-01 | 2026-11-30 | src/tax.sh: the tax rate was applied without clamping; src/discount.sh: a percent over 100 made the price negative | promoted:check | test:discount_clamps_percent | 2026-12-01 | 0 |
EOF
