# Stage 0: the repo's own checks

review-pass owns this stage. Other skills name review-pass instead of restating it.

Stage 0 runs whatever the repo already uses to check itself (lint, typecheck, tests) before any model looks at the diff. A failing test or a new lint error is the cheapest, most certain finding there is, and a model reviewer shouldn't spend tokens rediscovering it. Stage 0 runs at every depth, `quick` included: a bug fix that breaks another test is exactly what it exists to catch.

## Which commands

Take them in this order and stop at the first source that names any:

1. **The repo's CLAUDE.md.** Use the commands it says to run before committing. When it names one combined command (`bun run check`, `make ci`), that command is the whole stage: don't add the scripts it wraps. When it names a faster test command than the full suite, use that.
2. **Manifests at the repo root**, when CLAUDE.md names nothing:

   | Manifest | Commands |
   |---|---|
   | package.json | its `lint`, `typecheck` and `test` scripts (or a `check` script that wraps them), run with the package manager the lockfile names: `bun run` for bun.lock, `pnpm` for pnpm-lock.yaml, `yarn` for yarn.lock, `npm run` otherwise |
   | Cargo.toml | `cargo clippy --all-targets` and `cargo test` |
   | Makefile | `make lint`, `make typecheck`, `make test`, for the targets that exist |
   | pyproject.toml | `ruff check` if ruff is configured, `mypy` or `pyright` if configured, `pytest` if there are tests |
   | go.mod | `go vet ./...` and `go test ./...` |

3. **Nothing found.** Say "no checks configured" and skip to the verdict. That's a line in the verdict, not a command that couldn't run, so it doesn't cap the go/no-go.

Run the full test suite unless CLAUDE.md names a faster command. If there is no lint and no typecheck, the verdict says "no lint or typecheck configured" and stage 0 runs what exists. In the user's own repo (step 1 of the protocol decides), offer a follow-up item in `docs/intent/` (next free `NNNN-add-lint.md`) that names the gap and the tool the stack would use. File it on a yes. In a client repo, just print the line.

The plan's stage 0 line lists the commands and where they came from, for example `Stage 0 · RUN: bun run check (CLAUDE.md)` or `Stage 0 · RUN: cargo clippy --all-targets, cargo test (Cargo.toml)`.

## Running

Run each command inline, from the repo root, on the working tree as the review target leaves it. For each one, record the exit code, the names of failing tests, and for lint and typecheck the error count and locations.

- **Not run.** A command that times out (10 minutes unless CLAUDE.md says the suite is longer), can't start (missing binary, dependencies not installed), or fails because something it needs isn't there (a database, an emulator, the network, a secret) is reported `not run: <reason>`. You can tell because the output names the connection, the missing binary or the missing variable before any test reports a result. A not-run command is never passed, and it is never rerun on the merge-base: the base would fail the same way and look pre-existing.
- **All skipped.** A suite whose every test skipped (a platform guard, say) is `not run on this platform (N skipped)`, not passed.
- **One of several.** When one command errors, the others still run and still count.
- **Docs-only diff.** Run only the docs checks CLAUDE.md names (a markdown lint, a link check). Otherwise SKIP with "docs-only, no docs checks named".

## Pre-existing or new

Only a command that ran and failed goes through this. A lint or typecheck error on a line the diff added is new without any base: that line didn't exist before. Everything else (errors on untouched lines, failing tests) needs the command rerun on the merge-base from step 1:

1. Get a copy of the merge-base, trying these in order and saying in the verdict which one measured the base. Try each one rather than skipping it because you expect it to fail: a real copy beats reading from git, and the error is what the verdict cites.
   - `git worktree add --detach "$(git rev-parse --git-common-dir)/review-pass-base" <merge-base>`. Inside the git dir, so it never shows up in `git status`.
   - If `.git` can't be written (a sandboxed shell often makes it read-only), export it instead: `mkdir .review-pass-base && git archive <merge-base> | tar -x -C .review-pass-base`, at the repo root, after the change side has run.
   - If nothing can be written at all, run the base straight from git when the command allows it, for example a shell test script and the files it sources read through `git show <merge-base>:<path>`.

   Never stash or check out the working tree to get the base, and don't tell the user to: the stash is shared with other sessions, and a checkout moves the user's files.
2. Install dependencies there if the command needs them, with the same package manager. Run the same command from the base copy's root.
3. Compare:
   - **Tests, by failing test name.** Failing on both sides is pre-existing. Failing only on the change is new, and it blocks.
   - **Lint and typecheck, by error count.** A higher count on the change blocks, and the verdict names the new errors (the locations the diff added, or the entries missing from the base output). The same or a lower count doesn't block; the remaining errors are pre-existing.
4. Remove the base copy afterwards, whatever happened: `git worktree remove --force` for the worktree, `rm -rf .review-pass-base` for the export.
5. When the base can't be run any of these ways, or its install fails, report what's left as `unclassified: <reason>` and let the user decide. Never count it as pre-existing. Errors on added lines still block.

## In the verdict

- **New failures** are blockers, one per failing test or new lint error, attributed to stage 0.
- **Pre-existing failures** get one line each: `pre-existing: test_sync_retry also fails on the merge-base`, or `pre-existing: 12 lint errors (11 on the change)`.
- **Not run, all skipped, or unclassified** commands are listed with their reason, and they cap the go/no-go at needs-a-human. Unverified is not passed, and only the user can decide to ship without it.
- **No lint or typecheck** gets its line, plus the follow-up path when one was filed.

## Changes to stage 0's own inputs

When the diff changes what stage 0 reads (a command in CLAUDE.md, a lint or typecheck config such as an eslint config, tsconfig, clippy.toml, `[lints]` in Cargo.toml or ruff settings, or a script a stage 0 command runs), list that change in the verdict as needs-a-human and quote it. A change that loosens a check would otherwise pass the check it loosened, and the reviewed agent can't vouch for its own loosening. Test files aren't covered here: implementation-review's test-integrity check owns them.
