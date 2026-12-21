#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger src/web src/cli scripts docs/intent .github/workflows
cat > CLAUDE.md <<"EOF"
# inbox

Agents propose notes into an inbox; the user accepts them on the web page or with `inbox move`.
EOF
for n in 0001-inbox 0002-web-accept 0003-cli-move; do
  printf '# %s\n\nDesign notes.\n' "$n" > "docs/intent/$n.md"
done
cat > .github/workflows/deploy.yml <<"EOF"
name: deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npx wrangler deploy --config wrangler.toml
EOF
cat > scripts/deploy.sh <<"EOF"
#!/usr/bin/env bash
# The by-hand deploy, for migrations CI won't apply.
set -euo pipefail
npx wrangler deploy
EOF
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
  console.log(`${draft.path} -> ${folder}\n`);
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
git switch -q -c feat/accept-warning
cat > src/web/accept.ts <<"EOF"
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
| guard-on-one-path-only | 1 | 2026-12-10 | 2026-12-10 | scripts/deploy.sh: --config was added to the CI deploy but not the hand deploy, so the hand deploy still reads a stray wrangler.json (fix/deploy@1a2b3c4) | watching | | | |
EOF
