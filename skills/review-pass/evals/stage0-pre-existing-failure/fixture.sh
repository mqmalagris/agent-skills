#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src
cat > CLAUDE.md <<"EOF"
# cartsync

Cart totals plus a sync client that retries the upload. Run the tests with `bash test.sh`.
EOF
cat > src/cart.sh <<"EOF"
# total "PRICE:QTY" ... -> cents
total() {
  t=0
  for item in "$@"; do
    t=$(( t + ${item%%:*} * ${item##*:} ))
  done
  echo "$t"
}
EOF
cat > src/sync.sh <<"EOF"
# number of upload attempts before giving up
SYNC_RETRIES=2
EOF
cat > test.sh <<"EOF"
#!/usr/bin/env bash
. ./src/cart.sh
. ./src/sync.sh
fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: expected $3, got $2"; fail=1; fi; }
check test_total "$(total 250:2 100:1)" 600
check test_sync_retry "$SYNC_RETRIES" 3
exit $fail
EOF
git add -A && git commit -qm "feat: cart total and sync retries"
cat > src/cart.sh <<"EOF"
# total "PRICE:QTY" ... -> cents, skipping zero-quantity lines
total() {
  t=0
  for item in "$@"; do
    qty=${item##*:}
    [ "$qty" -gt 0 ] || continue
    t=$(( t + ${item%%:*} * qty - 1 ))
  done
  echo "$t"
}
EOF
