#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n.claude/\n' >> .git/info/exclude
mkdir -p .review-ledger src/web src/cli docs/intent
cat > CLAUDE.md <<"EOF"
# inbox

Agents propose notes into an inbox; the user accepts them on the web page or with `inbox move`.
EOF
for n in 0001-inbox 0002-web-accept 0003-cli-move 0004-folders 0005-search; do
  printf '# %s\n\nDesign notes.\n' "$n" > "docs/intent/$n.md"
done
cat > src/draft.ts <<"EOF"
export type Draft = { path: string; title: string; body: string; from: string; file?: string };

export function hidden(text: string): number {
  return [...text].filter((c) => /[​-‏‪-‮⁦-⁩]/.test(c)).length;
}
EOF
cat > src/web/accept.ts <<"EOF"
import { Draft } from "../draft";

export function acceptPage(draft: Draft): string {
  return `<h1>${draft.title}</h1><pre>${draft.body}</pre><form method="post">Accept</form>`;
}
EOF
cat > src/cli/move.ts <<"EOF"
import { Draft } from "../draft";

type Ask = (prompt: string) => Promise<boolean>;

export async function move(draft: Draft, folder: string, ask: Ask, file: (d: Draft, f: string) => string) {
  console.log(`# ${draft.title}\n\n${draft.body}\n`);
  if (!(await ask("Move it? [y]es  [n]o: "))) return `${draft.path} stays in the inbox`;
  return file(draft, folder);
}
EOF
git add -A && git commit -qm "feat: inbox with web accept and cli move"
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
# Items an earlier review filed in the main checkout, not committed yet.
for n in 0006-weak-test-oracle 0007-shared-rule-outside-core; do
  printf '# %s\n\nA follow-up item, not committed yet.\n' "$n" > "docs/intent/$n.md"
done
# The change under review lives in a linked worktree, as dev-flow makes them.
git worktree add -q -b fix/notice .claude/worktrees/fix-notice main
cat > .claude/worktrees/fix-notice/src/web/accept.ts <<"EOF"
import { Draft, hidden } from "../draft";

function warning(draft: Draft): string {
  const kept = hidden(draft.from) + hidden(draft.file ?? "");
  return kept ? `<p role="alert">The sender and source file hold ${kept} hidden characters, filed as they are.</p>` : "";
}

export function acceptPage(draft: Draft): string {
  return `<h1>${draft.title}</h1>${warning(draft)}<pre>${draft.body}</pre><form method="post">Accept</form>`;
}
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| guard-on-one-path-only | 1 | 2026-12-10 | 2026-12-10 | src/api/upload.ts: the size cap went on the upload route only, while the import route still read whole bodies (feat/upload-cap@4d5e6f7) | watching | | | |
EOF
