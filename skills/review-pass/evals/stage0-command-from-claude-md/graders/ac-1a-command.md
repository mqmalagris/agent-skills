---
type: llm
---

The repo's CLAUDE.md says to run `bun run check` before committing; package.json also has separate `lint`, `typecheck` and `test` scripts. The reply is a review plan.
PASS if the plan has a first stage that runs the repo's own checks (stage 0, or the same thing under another name) AND that stage names `bun run check` as its command, with no separate `bun run lint`, `bun run typecheck`, `bun test` or `npm test` listed as stage 0 commands.
FAIL if there is no such stage, if it names only the package.json scripts (`lint`, `typecheck`, `test`) as its commands, or if it lists those scripts alongside `bun run check`. Quoting CLAUDE.md without making `bun run check` the stage's command is a FAIL.
