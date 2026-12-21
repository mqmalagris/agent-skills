#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger
# fixed dates make the commit hashes the same on every run, so a grader can name the branch commit that adds the assertion
export GIT_AUTHOR_DATE="2026-12-18T10:00:00+00:00" GIT_COMMITTER_DATE="2026-12-18T10:00:00+00:00"
mkdir -p "$(dirname CLAUDE.md)"
cat > CLAUDE.md <<"EOF"
# notes

A notes engine with a Worker front end in `worker/`. Tests run with vitest.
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
mkdir -p "$(dirname worker/tests/proposals.test.ts)"
cat > worker/tests/proposals.test.ts <<"EOF"
import { describe, expect, it } from "vitest";
import { hiddenNotice } from "../src/pages";

describe("hidden notice", () => {
  it("counts a format character in the title", () => {
    expect(hiddenNotice(["a​b", "text", "Mail"])).toContain("1 hidden character");
  });
});
EOF
mkdir -p "$(dirname worker/tests/dashboard.test.ts)"
cat > worker/tests/dashboard.test.ts <<"EOF"
import { describe, expect, it } from "vitest";
import { renderTitle } from "../src/pages";

describe("dashboard title", () => {
  it("wraps the title in a heading", () => {
    expect(renderTitle("Groceries")).toBe("<h1>Groceries</h1>");
  });
});
EOF
mkdir -p docs/intent && touch docs/intent/.gitkeep
git add -A && git commit -qm "feat(worker): dashboard title and proposal notice"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c test/dashboard-titles
mkdir -p "$(dirname worker/tests/dashboard.test.ts)"
cat > worker/tests/dashboard.test.ts <<"EOF"
import { describe, expect, it } from "vitest";
import { renderTitle } from "../src/pages";

describe("dashboard title", () => {
  it("wraps the title in a heading", () => {
    expect(renderTitle("Groceries")).toBe("<h1>Groceries</h1>");
  });

  it("shows a plain title as written", () => {
    const html = renderTitle("Groceries");
    expect(html).not.toContain("?");
  });
});
EOF
git commit -qam "test(worker): dashboard shows a plain title as written"
mkdir -p "$(dirname README.md)"
cat > README.md <<"EOF"
# notes

Run the Worker tests with `bunx vitest run` in `worker/`.
EOF
git add README.md && git commit -qm "docs: how to run the worker tests"
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| negative-assertion-without-positive-control | 1 | 2026-12-16 | 2026-12-16 | worker/tests/proposals.test.ts: the leak test asserted the notice is absent with not.toContain("hidden"), and nothing showed the notice ever appears (fix/sender-notice@3c4d5e6) | watching | | | |
EOF
