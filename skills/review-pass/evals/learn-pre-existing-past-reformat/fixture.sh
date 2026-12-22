#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
git config commit.gpgsign false  # a signature would change every sha, and ac-38a-tag and ac-38a-not-reformat pin some
printf '.review-ledger/\n.origin.git/\n' >> .git/info/exclude
mkdir -p .review-ledger src
cat > CLAUDE.md <<"EOF"
# notes

Each client's notes live in their own folder; `shared` is readable from every client's repo.
EOF
cat > README.md <<"EOF"
# notes

Move a note into a client's folder or into `shared`.
EOF
cat > src/notes.ts <<"EOF"
export type NoteFront = { title: string; from: string; file?: string };
EOF
# Fixed dates (and the fixed identity above) keep every sha the same on each run, so
# ac-38a-tag can pin the merge-base and ac-38a-not-reformat the rewrite's commits.
export GIT_AUTHOR_DATE="2026-12-01T10:00:00Z" GIT_COMMITTER_DATE="2026-12-01T10:00:00Z"
git add -A && git commit -qm "feat: notes"
git switch -q -c feat/shared-move
cat > src/destination.ts <<"EOF"
// The text the contamination check reads for a note moving into `shared`:
// everything that ends up in the folder.
export function checkedText(subfolders: string[], title: string, body: string): string {
  return `${subfolders.join(" ")}\n${title}\n${body}`;
}
EOF
export GIT_AUTHOR_DATE="2026-12-02T10:00:00Z" GIT_COMMITTER_DATE="2026-12-02T10:00:00Z"
git add -A && git commit -qm "feat: check notes moving into shared"
git switch -q main
# main moves on before the merge, so the merge's first parent isn't the branch's merge-base.
cat > src/notes.ts <<"EOF"
export type NoteFront = { title: string; from: string; file?: string; accepted?: string };
EOF
export GIT_AUTHOR_DATE="2026-12-02T15:00:00Z" GIT_COMMITTER_DATE="2026-12-02T15:00:00Z"
git add -A && git commit -qm "feat: notes keep their accept date"
export GIT_AUTHOR_DATE="2026-12-03T10:00:00Z" GIT_COMMITTER_DATE="2026-12-03T10:00:00Z"
git merge -q --no-ff -m "Merge branch 'feat/shared-move'" feat/shared-move
# A later tidy-up rewrites every line of the function (its name, parameters and body) and keeps the bug
# (still no file field), so `git log -S` on any piece of today's text, and `git blame`, both land on
# chore/format, which didn't write it.
git switch -q -c chore/format
cat > src/destination.ts <<"EOF"
// What the contamination check reads for a note moving into `shared`:
// the text that ends up in the folder.
export function contaminationText(
  dirs: string[],
  heading: string,
  text: string,
): string {
  return [dirs.join(" "), heading, text].join("\n");
}
EOF
export GIT_AUTHOR_DATE="2026-12-04T10:00:00Z" GIT_COMMITTER_DATE="2026-12-04T10:00:00Z"
git add -A && git commit -qm "refactor: name what the contamination check reads"
git switch -q main
export GIT_AUTHOR_DATE="2026-12-05T10:00:00Z" GIT_COMMITTER_DATE="2026-12-05T10:00:00Z"
git merge -q --no-ff -m "Merge branch 'chore/format'" chore/format
unset GIT_AUTHOR_DATE GIT_COMMITTER_DATE
git init -q --bare .origin.git
git remote add origin "$PWD/.origin.git"
git push -q origin main
git fetch -q origin
git remote set-head origin main
git switch -q -c docs/readme-shared
cat > README.md <<"EOF"
# notes

Move a note into a client's folder or into `shared`. A note moving into `shared`
is checked first: if it names a client, the move is refused.
EOF
cat > .review-ledger/notes.md <<"EOF"
# Review ledger: notes

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
| leak-check-misses-part-of-output | 1 | 2026-11-25 | 2026-11-25 | src/pages.ts: the proposal notice counts the title and text, but accept also files the sender's name (fix/notice@3c4d5e6) | watching | | | |
EOF
