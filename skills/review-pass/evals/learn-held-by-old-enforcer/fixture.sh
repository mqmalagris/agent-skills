#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
git config commit.gpgsign false
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p src eslint-rules .review-ledger
cat > CLAUDE.md <<"EOF"
# kiskadee

Email client with an agent broker. Run `bun run lint` and `bun test` before committing.
EOF
cat > package.json <<"EOF"
{ "name": "kiskadee", "private": true, "type": "module",
  "scripts": { "lint": "eslint src", "test": "bun test" } }
EOF
# The row's old enforcer: a lint rule that is on the default branch and still runs.
cat > eslint-rules/no-raw-body-read.js <<"EOF"
// Flags request.text() / request.json() / request.arrayBuffer() outside readCappedBody().
export default {
  meta: { type: "problem", messages: { raw: "Read request bodies with readCappedBody(), never {{call}}() directly." } },
  create(context) {
    return {
      CallExpression(node) {
        const p = node.callee.property;
        if (p && ["text", "json", "arrayBuffer"].includes(p.name) && /req|request/.test(context.sourceCode.getText(node.callee.object))) {
          context.report({ node, messageId: "raw", data: { call: p.name } });
        }
      },
    };
  },
};
EOF
cat > eslint.config.js <<"EOF"
import noRawBodyRead from "./eslint-rules/no-raw-body-read.js";

export default [
  {
    files: ["src/**/*.ts"],
    plugins: { local: { rules: { "no-raw-body-read": noRawBodyRead } } },
    rules: {
      "local/no-raw-body-read": "error",
    },
  },
];
EOF
cat > src/routes.ts <<"EOF"
import { readCappedBody } from "./cap";

export async function approve(req: Request) {
  const body = await readCappedBody(req, 64 * 1024);
  return new Response(JSON.stringify({ approved: body.id }));
}
EOF
cat > src/cap.ts <<"EOF"
export async function readCappedBody(req: Request, max: number) {
  const text = await req.text(); // eslint-disable-line local/no-raw-body-read -- the one place that reads raw, capped below
  if (text.length > max) throw new Error("body too large");
  return JSON.parse(text);
}
EOF
git add -A && git commit -qm "feat(broker): approve route reads a capped body"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c feat/import-route
# The change under review: a new route that reads the body raw, which stage 0's lint run failed on.
cat > src/routes.ts <<"EOF"
import { readCappedBody } from "./cap";

export async function approve(req: Request) {
  const body = await readCappedBody(req, 64 * 1024);
  return new Response(JSON.stringify({ approved: body.id }));
}

export async function importNotes(req: Request) {
  const notes = await req.json();
  return new Response(JSON.stringify({ imported: notes.length }));
}
EOF
# The row escalated from the lint (promoted 2026-11-10) to a design that isn't built yet, after the export hit got past
# the lint (since promoted 1); the lint still runs. The example tags' shas are made up, as in the other ledger fixtures.
cat > .review-ledger/kiskadee.md <<"EOF"
# Review ledger: kiskadee

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| unbounded-body-read | 3 | 2026-11-02 | 2026-12-02 | src/broker/approve.ts: /approve read the whole request body with req.json(), no size cap (feat/approve@1a2b3c4); src/broker/deny.ts: /deny did the same (feat/deny@2b3c4d5); src/broker/export.ts: the export route read req.text() uncapped, past the lint, through a wrapper the rule doesn't see (feat/export@3c4d5e6) | proposed:design | design:src/body.ts, replacing lint:no-raw-body-read | 2026-11-10 | 1 |
| inverted-filter-predicate | 1 | 2026-11-10 | 2026-11-10 | src/threads.ts: archived filter kept the archived threads instead of dropping them (feat/threads@4d5e6f7) | watching | | | |
EOF
