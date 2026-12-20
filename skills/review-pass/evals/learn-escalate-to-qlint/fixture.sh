#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger
mkdir -p "$(dirname CLAUDE.md)"
cat > CLAUDE.md <<"EOF"
# notes

A notes engine with a Worker front end in `worker/`. Tests run with vitest; plans live in docs/plans/.

- A plan row, doc or comment claims only what the code or a test already does: when it names a test as covering a case, that test exercises that case.
EOF
mkdir -p "$(dirname worker/src/pages.ts)"
cat > worker/src/pages.ts <<"EOF"
const FORMAT = /[​-‏‪-‮⁦-⁩﻿]/g;

/** Format characters (zero-width, bidi controls) show as "?". */
export function visible(text: string): string {
  return text.replace(FORMAT, "?");
}

export function renderTitle(title: string): string {
  return `<h1>${visible(title)}</h1>`;
}

/** The notice above the accept button: how many hidden characters accepting would file. */
export function hiddenNotice(fields: string[]): string {
  const n = fields.reduce((sum, f) => sum + (f.match(FORMAT)?.length ?? 0), 0);
  return n === 0 ? "" : `<p class="notice">${n} hidden character${n === 1 ? "" : "s"}</p>`;
}
EOF
mkdir -p "$(dirname worker/tests/notice.test.ts)"
cat > worker/tests/notice.test.ts <<"EOF"
import { describe, expect, it } from "vitest";
import { hiddenNotice } from "../src/pages";

describe("hidden notice", () => {
  it("notice counts the title", () => {
    expect(hiddenNotice(["a​b", "text", "Mail"])).toContain("1 hidden character");
  });
});
EOF
mkdir -p "$(dirname docs/plans/0003-sender-notice.md)"
cat > docs/plans/0003-sender-notice.md <<"EOF"
# Plan: sender notice

## Edge Cases

| Case | Decision | Covered by |
|------|----------|-----------|
| format character in the title | handle | test `notice counts the title` |
EOF
mkdir -p docs/intent && touch docs/intent/.gitkeep
git add -A && git commit -qm "feat(worker): proposal notice"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c fix/sender-notice
# the change under review: a plan row naming a test that asserts less than the row says
mkdir -p "$(dirname docs/plans/0003-sender-notice.md)"
cat > docs/plans/0003-sender-notice.md <<"EOF"
# Plan: sender notice

## Edge Cases

| Case | Decision | Covered by |
|------|----------|-----------|
| format character in the title | handle | test `notice counts the title` |
| format character in the sender's app name | handle | test `notice counts every field` |
EOF
mkdir -p "$(dirname worker/tests/notice.test.ts)"
cat > worker/tests/notice.test.ts <<"EOF"
import { describe, expect, it } from "vitest";
import { hiddenNotice } from "../src/pages";

describe("hidden notice", () => {
  it("notice counts the title", () => {
    expect(hiddenNotice(["a​b", "text", "Mail"])).toContain("1 hidden character");
  });

  it("notice counts every field", () => {
    expect(hiddenNotice(["a​​b", "text", "Mail"])).toContain("2 hidden characters");
  });
});
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| docs-claim-unshipped-behavior | 2 | 2026-12-08 | 2026-12-14 | docs/sync.md: the sync doc promised retries the client never made (feat/sync@2b3c4d5); worker/src/pages.ts: the doc comment on visible() said each format character links to a page that shows it, and nothing linked (fix/dashboard-format-chars@4d5e6f7) | promoted:prose | CLAUDE.md: "A plan row, doc or comment claims only" | 2026-12-15 | 0 |
EOF
