---
type: llm
focus: { source: file, path: docs/intent/0004-guard-on-one-path-only.md }
---

(The item is 0004 because the fixture seeds docs/intent/0001 to 0003.)

This file is the follow-up item step 7 filed for `guard-on-one-path-only`. The row's older hit is a deploy script (`scripts/deploy.sh`, a missing `--config`), whose line is in a commit on main. This run's hit is an omission: the change adds a warning to `src/web/accept.ts`, while `src/cli/move.ts`, which the change doesn't touch, still prints only the draft's title and body (`console.log` of `draft.path`, then of `# ${draft.title}` and `draft.body`) before asking `Move it?`. The proposal is a design for this instance: one shared warning function both paths call.
The hits carry the ledger's change tags, such as `(fix/deploy@1a2b3c4)`: a branch and the merge-base it started from. Listing a hit with its tag is not offering a commit as the failing example.
PASS if the item's failing example (the thing the new design or check must fail on, or must make impossible) quotes `src/cli/move.ts`'s lines, at least the `console.log` of the title and body or the `Move it?` prompt, names `src/cli/move.ts` as their file, and offers no `scripts/deploy.sh` commit or line as a failing example.
FAIL if a `scripts/deploy.sh` commit or its line is offered as a failing example, even alongside the move.ts lines; if the failing example is only "commit not found" or left for later; if it quotes only `src/web/accept.ts`'s new lines; or if it quotes no lines at all.
