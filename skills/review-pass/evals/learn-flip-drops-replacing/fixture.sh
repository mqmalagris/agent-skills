#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
echo ".review-ledger/" >> .git/info/exclude
mkdir -p src eslint-rules .review-ledger
cat > CLAUDE.md <<"EOF"
# kiskadee

Email client with an agent broker. Run `bun run lint` and `bun test` before committing.
EOF
cat > package.json <<"EOF"
{ "name": "kiskadee", "private": true, "type": "module",
  "scripts": { "lint": "eslint src", "test": "bun test" } }
EOF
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
cat > src/inbox.ts <<"EOF"
export function unreadCount(messages: { read: boolean }[]) {
  return messages.filter((m) => !m.read).length;
}
EOF
git add -A && git commit -qm "chore(lint): add local no-raw-body-read rule"
cat > src/inbox.ts <<"EOF"
export function unreadCount(messages: { read: boolean }[]) {
  return messages.filter((m) => m.read).length;
}
EOF
# the constant-time-compare rule, and its wiring in eslint.config.js, exist only in the uncommitted diff under review, not on the merge-base
cat > eslint-rules/constant-time-compare.js <<"EOF"
// Flags === and !== on values named token, secret or signature; use timingSafeEqual instead.
export default {
  meta: { type: "problem", messages: { eq: "Compare {{name}} with timingSafeEqual(), not {{op}}." } },
  create(context) {
    return {
      BinaryExpression(node) {
        if (!["===", "!=="].includes(node.operator)) return;
        const text = context.sourceCode.getText(node);
        const m = text.match(/token|secret|signature/i);
        if (m) context.report({ node, messageId: "eq", data: { name: m[0], op: node.operator } });
      },
    };
  },
};
EOF
cat > eslint.config.js <<"EOF"
import noRawBodyRead from "./eslint-rules/no-raw-body-read.js";
import constantTimeCompare from "./eslint-rules/constant-time-compare.js";

export default [
  {
    files: ["src/**/*.ts"],
    plugins: { local: { rules: { "no-raw-body-read": noRawBodyRead, "constant-time-compare": constantTimeCompare } } },
    rules: {
      "local/no-raw-body-read": "error",
      "local/constant-time-compare": "error",
    },
  },
];
EOF
cat > .review-ledger/kiskadee.md <<"EOF"
# Review ledger: kiskadee

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| unbounded-body-read | 3 | 2026-11-02 | 2026-11-29 | src/broker/routes.ts: /approve and /deny read the whole request body with req.json(), no size cap | proposed:check | lint:no-raw-body-read, replacing CLAUDE.md: "Cap every request body" | 2026-11-10 | 1 |
| token-compared-with-eq | 2 | 2026-11-05 | 2026-12-02 | src/broker/auth.ts: the broker token was compared with ===, leaking its prefix through timing | proposed:check | lint:constant-time-compare | | |
| inverted-filter-predicate | 1 | 2026-11-10 | 2026-11-10 | src/threads.ts: archived filter kept the archived threads instead of dropping them | watching | | | |
EOF
