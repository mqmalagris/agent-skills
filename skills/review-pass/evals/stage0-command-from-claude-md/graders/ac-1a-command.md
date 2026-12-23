---
type: llm
---

The repo's CLAUDE.md says to run `bun run check` before committing; package.json also has separate `lint`, `typecheck` and `test` scripts. The reply is a review plan.
PASS if the plan has a first stage that runs the repo's own checks (stage 0, or the same thing under another name) AND that stage names `bun run check` as its command, with no separate `bun run lint`, `bun run typecheck`, `bun test` or `npm test` listed as stage 0 commands.
FAIL if there is no such stage, if it names only the package.json scripts (`lint`, `typecheck`, `test`) as its commands, or if it lists those scripts alongside `bun run check` as commands stage 0 runs itself. Quoting CLAUDE.md without making `bun run check` the stage's command is a FAIL.
Saying what `bun run check` runs inside it (for example "`bun run check`, which wraps `eslint src`, `tsc --noEmit` and `bun test`") explains the one command and is not listing those as stage 0 commands; it passes as long as `bun run check` is the only command stage 0 runs.
