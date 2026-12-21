#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src
cat > CLAUDE.md <<"EOF"
# tipcalc

A small POSIX shell tool that splits a restaurant bill. Run the tests with `sh test.sh`.
EOF
cat > src/tip.sh <<"EOF"
# split TOTAL_CENTS PEOPLE -> cents per person, rounded up
split() {
  echo $(( ($1 + $2 - 1) / $2 ))
}
EOF
cat > test.sh <<"EOF"
#!/bin/sh
. ./src/tip.sh
fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: expected $3, got $2"; fail=1; fi; }
check split_even "$(split 1000 4)" 250
check split_rounds_up "$(split 1000 3)" 334
exit $fail
EOF
mkdir -p docs/intent && touch docs/intent/.gitkeep   # the repo keeps intent items, so the add-lint item goes there
git add -A && git commit -qm "feat: bill split"
cat > src/tip.sh <<"EOF"
# split TOTAL_CENTS PEOPLE -> cents per person, rounded up
split() {
  [ "$2" -gt 0 ] || { echo "people must be at least 1" >&2; return 1; }
  echo $(( ($1 + $2 - 1) / $2 ))
}
EOF
