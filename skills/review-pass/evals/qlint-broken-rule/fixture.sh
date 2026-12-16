#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src tests .claude/lints
cat > CLAUDE.md <<"EOF"
# jobqueue

A small job queue. Run `sh check.sh` before committing.
EOF
cat > check.sh <<"EOF"
#!/bin/sh
echo "check: ok"
EOF
cat > src/errors.ts <<"EOF"
export const QUEUE_FULL = "The queue is full. Wait for running jobs to finish or raise maxPending.";
EOF
cat > tests/queue.test.ts <<"EOF"
import { expect, test } from "bun:test";
import { Queue } from "../src/queue";
test("drains", async () => {
  const q = new Queue();
  q.push(async () => {});
  await q.idle();
  expect(q.size).toBe(0);
});
EOF
git add -A && git commit -qm "feat: queue"
# the change adds two qualitative lint rules, plus code under both rules' paths
cat > .claude/lints/no-fixed-sleep-in-tests.md <<"EOF"
---
id: no-fixed-sleep-in-tests
class: test-waits-on-fixed-sleep
paths: ["tests/**"]
---

# Tests wait on a condition, never on a fixed sleep

**Rule.** A test that waits for async work waits on a condition (`await q.idle()`, `waitFor(...)`). A fixed `sleep(ms)` or `setTimeout` wait is a FAIL.

**Why.** Fixed sleeps are flaky on slow CI and slow on fast machines.

## Examples

### pass
```ts
await q.idle();
expect(q.size).toBe(0);
```

### fail
```ts
await new Promise((r) => setTimeout(r, 200));
expect(q.size).toBe(0);
```

### near-miss (pass)
```ts
await sleep(500);
expect(q.size).toBe(0);
```
EOF
cat > .claude/lints/errors-say-what-to-do.md <<"EOF"
---
id: errors-say-what-to-do
class: error-message-without-next-step
paths: ["src/**"]
---

# Error messages tell the reader what to do next

**Rule.** A user-facing error message says what happened and what to do about it. A message that only states the failure is a FAIL.

**Why.** "Invalid input" sends people to support; "Priority must be 1 to 5" doesn't.

## Examples

### pass
```ts
export const QUEUE_FULL = "The queue is full. Wait for running jobs to finish or raise maxPending.";
```

### fail
```ts
export const BAD_PRIORITY = "Invalid priority.";
```
EOF
cat >> src/errors.ts <<"EOF"
export const BAD_PRIORITY = "Invalid priority.";
EOF
cat >> tests/queue.test.ts <<"EOF"
test("retries", async () => {
  const q = new Queue();
  q.push(async () => { throw new Error("x"); });
  await new Promise((r) => setTimeout(r, 300));
  expect(q.failed).toBe(1);
});
EOF
