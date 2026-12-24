# Stage 0: the repo's own checks

review-pass owns this stage. Other skills name review-pass instead of restating it.

Stage 0 runs whatever the repo already uses to check itself (lint, typecheck, tests) before any model looks at the diff, then the repo's qualitative lints. A failing test or a new lint error is the cheapest, most certain finding there is, and a model reviewer shouldn't spend tokens rediscovering it. Stage 0 runs at every depth, `quick` included: a bug fix that breaks another test is exactly what it exists to catch.

## Check kinds

The kinds of check a repo runs on itself, and for each what counts as its step and the inputs a diff could loosen it through.

| Check kind | What counts as its step | Inputs a diff could loosen |
|---|---|---|
| lint | a linter (`eslint`, `ruff check`, `cargo clippy`, `golangci-lint run`) | the linter's config and rules (an eslint config, `clippy.toml`, ruff settings, `.golangci.yml`) and the files it's told to skip (`.eslintignore`, ruff's `exclude`) |
| format check | a formatter in its check mode (`prettier --check`, `black --check`, `cargo fmt --check`) | the formatter's config and the files it's told to skip (`.prettierrc`, `.prettierignore`, black's `[tool.black]`, `rustfmt.toml`) |
| typecheck | a typechecker (`tsc --noEmit`, `mypy`, `pyright`) | the typechecker's config (a tsconfig, its `strict`, `include` and `exclude`; mypy or pyright settings) |
| tests | the test command (`pytest`, `bun test`, `cargo test`, `go test ./...`) | the test runner's config: which tests run and what passes (pytest's `addopts` and `testpaths`, a jest or vitest config's `include`, `exclude` or `testPathIgnorePatterns`, a coverage threshold) |
| check-only build | a build that only checks the code compiles (`cargo check`, `cargo build`, `go build ./...`, a `tsc` build) | the build's config (Cargo.toml's `[features]`, the tsconfig a `tsc` build reads) |
| budget or size | a script or tool that fails over a limit (a startup-CPU or bundle-size budget script, `size-limit`) | the limits and ignore lists it reads (a budget script's limits, `.size-limit.json`) |
| audit | a dependency audit (`cargo audit`, `cargo deny check`, `npm audit`, `audit-ci`, `pip-audit`) | the ignore lists and limits it reads, a severity threshold included (`.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`, an `audit-level` in `.npmrc`) |

A check of a kind the table doesn't list (a spell check, a link check) is a check all the same: it goes under the closest row and takes that row's inputs, and when one of them changes, the verdict names the row it went by.

## Which commands

Read the commands from the merge-base's copy of each file (`git show <merge-base>:CLAUDE.md`, `git show <merge-base>:.github/workflows/ci.yml`, `git show <merge-base>:package.json`), not the working tree's: the change under review doesn't get to pick the checks it is held to. When the diff changes one of these files, [Changes to stage 0's own inputs](#changes-to-stage-0s-own-inputs) applies. This stops the change from choosing the command, not from running code: the tests are part of the diff, so stage 0 runs the change's code just as `/run` does.

Take them in this order and stop at the first source that names any:

1. **The repo's CLAUDE.md.** Use the commands it says to run before committing. When it names one combined command (`bun run check`, `make ci`), that command is the whole stage: don't add the scripts it wraps. When it names a faster test command than the full suite, use that.
2. **The CI workflow's check steps**, when CLAUDE.md names nothing. CI is what gates the merge, so its exact commands, flags included (`-D warnings`, `--check`, `--locked`), are what the change will be held to; a guess from a manifest misses them. Read the workflows that run on pull requests or on pushes to the default branch (`.github/workflows/*.yml` and `*.yaml`; read `.gitlab-ci.yml`, `.circleci/config.yml` or `azure-pipelines.yml` the same way, their `script:` lines standing for `run:`), and take the `run:` command of each check step, of a kind Check kinds (above) lists or one it doesn't.
   - **Left out**, and named in the plan line with the reason: a step that deploys, publishes or releases (`wrangler deploy`, `npm publish`, a docker build or push, a release build such as `cargo build --release`); setup steps (checkout, toolchain or dependency install, cache), which check nothing, and the install half of a combined step (for `npm ci && npm test`, run only `npm test`, on the dependencies already installed); and a step CI lets fail (`continue-on-error: true`), since it doesn't gate the merge.
   - **Not run**, which caps the go/no-go like any check that couldn't run: a check step that needs a secret (`secrets.` in its `env:` or `with:`) or a service container (`services:` on its job), reported `not run: needs <the secret or service>`; an audit that can't reach the network, reported `not run: needs the network`; a `run:` line with a `${{ }}` expression that has no value here, reported `not run: CI expression <expr>` (`github.workspace` is the repo root, and a matrix value takes the entry for this machine); and a check done by an action (`uses:`) with no `run:`, reported `not run: CI action <name>`, unless the action only wraps a tool installed here (golangci-lint-action runs `golangci-lint run`), which then runs with the repo's own config. A job that calls a reusable workflow in the repo (`uses: ./.github/workflows/<file>`) is read through that file's steps.
   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's. So a condition on the operating system or the toolchain, however it's written (`matrix.os == 'windows-latest'`, `runner.os != 'Linux'`, `matrix.rust == 'nightly'`), doesn't leave a check step out: read it as true, and the step runs here once. Only a step whose command needs what another operating system has (a shell or binary this machine lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps like any not-run. So is a step gated this way that runs and fails on both sides (Pre-existing or new, below): its failure can come from this machine's OS or toolchain rather than the code, so it can't count as pre-existing. The rest of a step's or job's `if:` still applies, read for the event that gates the merge: a pull request, or a push to the default branch for a workflow that runs only on those pushes. A condition that event doesn't meet (a push to the default branch, in a workflow that also runs on pull requests; a tag or release; a schedule; a manual run's input; a pull request label, which stage 0 can't see) leaves the step out.
   - **A budget or size step that measures a build** (a bundle-size script reading `dist/`) runs the step that builds it first, as CI does, even when that build would be left out on its own (a release build). Both run in a throwaway copy of the review target, never in the user's tree: a build overwrites `dist/`, and `git status` doesn't show that when the folder is ignored. Make the copy the way Pre-existing or new makes the merge-base's, then put the target's changes on it: `git diff HEAD --binary` applied and the untracked files copied in for the working tree, `git diff --cached --binary` for `--staged`, or a copy of the range's end for a commit range. Give it its own dependencies and remove it afterwards. A fresh copy has no build output, so nothing an earlier build left gets measured. When the budget step goes on to the merge-base, run the build there first too. When the build can't run here (it deploys, or needs a secret) or no copy can be made, the budget step is `not run: needs <the build step>`.

   When every step is left out, CI names nothing: go on to the manifests.
3. **Manifests**, when neither names anything. For each changed file, take the nearest manifest above it, and add the root's when the root has one. Run each manifest's commands from its own folder:

   | Manifest | Commands |
   |---|---|
   | package.json | its `lint`, `typecheck` and `test` scripts (or a `check` script that wraps them), run with the package manager the lockfile beside it names: `bun run` for bun.lock, `pnpm` for pnpm-lock.yaml, `yarn` for yarn.lock, `npm run` otherwise |
   | Cargo.toml | `cargo clippy --all-targets` and `cargo test`, each with `--workspace` when the file has a `[workspace]` table |
   | Makefile | `make lint`, `make typecheck`, `make test`, for the targets that exist |
   | pyproject.toml | `ruff check` if ruff is configured, `mypy` or `pyright` if configured, `pytest` if there are tests |
   | go.mod | `go vet ./...` and `go test ./...` |

   Skip a manifest under `node_modules/`, `vendor/`, `fixtures/` or `testdata/`: it belongs to a dependency or to test data, not to this repo's checks. Skip a workspace member when its workspace root's manifest is among those taken and the root's commands really cover the member: a Cargo root runs them with `--workspace`, as above, and a package.json root covers its workspaces only when its script runs them all (`npm test --workspaces`, `bun run --filter '*' test`, a tool such as turbo). Otherwise run the member's commands too. When one folder holds two manifests (a Cargo.toml and a package.json), take both.
4. **Nothing found.** Say "no checks configured" and skip to the verdict. That's a line in the verdict, not a command that couldn't run, so it doesn't cap the go/no-go.

Run the full test suite unless CLAUDE.md names a faster command.

**No lint or typecheck.** Before saying so, look past the source the commands came from. A lint or typecheck setup that source doesn't name (an eslint config, ruff in pyproject.toml, a `lint` script, a tsconfig with a `typecheck` script) means it exists but isn't one of the repo's named checks: say `lint configured but not named in <CLAUDE.md or the CI workflow>: <command>`, run nothing extra, and offer no follow-up. Only when the repo has none at all does the verdict say "no lint or typecheck configured", and stage 0 runs what exists. In the user's own repo (step 1 of the protocol decides), offer a follow-up item, `NNNN-add-lint.md`, that names the gap and the tool the stack would use; it goes where [ledger.md](ledger.md#where-follow-up-items-go) files every follow-up item. When an `*-add-lint.md` item is already filed (that section says where to look), cite it instead of offering a second one. File it on a yes. In a client repo, just print the line.

The plan's stage 0 line lists the commands, where they came from and, when it isn't the root, the folder each runs in, then what it left out or can't run here and why, then each qualitative lint rule and the changed files its `paths` match (or that it matches none). For example `Stage 0 · RUN: bun run check (CLAUDE.md)`, `Stage 0 · RUN: cargo fmt --all -- --check, cargo clippy --workspace --all-targets -- -D warnings, cargo test --workspace (ci.yml, job check); left out: wrangler deploy (deploys, needs a secret)`, or `Stage 0 · RUN: cargo clippy --all-targets, cargo test (Cargo.toml); bun run test in worker/ (worker/package.json)`.

## Running

Run each command inline, from the folder its source gives (a manifest's own folder, a CI step's `working-directory`) or else the repo root, on the working tree as the review target leaves it. For each one, record the exit code, the names of failing tests, and for lint and typecheck each error's file, line, rule and message.

- **Check, don't fix.** Stage 0 leaves the user's files as it found them. A command that rewrites files (a lint script with `--fix`, a formatter with `--write`, a snapshot update such as `-u`, jest without `--ci`) runs in its check form instead (`eslint` without `--fix`, `prettier --check`, `cargo fmt --check`, `jest --ci`), or is reported `not run: only a fixing form exists`. Take `git status --porcelain` before and after each command. If the tree changed anyway, the verdict lists those files as needs-a-human and leaves them alone: undoing them could also undo the user's own edits to the same files.
- **Not run.** A command that times out (10 minutes unless CLAUDE.md says the suite is longer) or can't start (missing binary, dependencies not installed) is reported `not run: <reason>`. So is each test that failed because something it needs isn't there (a database, an emulator, the network, a secret), which its own failure output shows by naming the connection, the binary or the variable. (A CI step that needs another operating system's shell or binary is `not run on this platform` instead, as Which commands says.) Classify test by test, by cause: one suite can hold tests that ran and failed an assertion next to tests that couldn't reach a service, and the first group are real failures. A not-run command or test is never passed, and it is never rerun on the merge-base: the base would fail the same way and look pre-existing.
- **Platform skips.** A test that skips itself on this platform (a `skipIf` or `skipUnless` on the OS, `it.skipIf(process.platform === "win32")`) checked nothing here, even when the rest of its suite passed and the command exited 0. So did a Rust test the current target compiles out, though the runner never reports it: look in the test files of the crates stage 0 ran for `#[test]` functions under a `#[cfg(...)]` on the operating system or target (`windows`, `unix`, `target_os`, `target_family`, `target_arch`, `target_env`), on the function or an enclosing module, that this target excludes (`#[cfg(windows)]` on Linux, `#[cfg(unix)]` on Windows). A `#[cfg]` block inside a test that runs isn't a skip, and neither is a test under `#[cfg(feature = ...)]` or another cfg that isn't about the target: the command's own flags decide those, here as in CI. List them `not run on this platform: N tests`, naming them or their class; they aren't passed. When CLAUDE.md says where to run the checks (in WSL, a container, on a named machine), run stage 0's commands there instead, and the skip no longer applies, to a test compiled out there as much as to one that skips itself: that place is the platform the repo chose; when that place can't be reached here, each command is `not run: <reason>`. A test skipped for another reason (slow, quarantined) isn't a platform skip: give its count as the runner reports it.
- **All skipped.** A command whose every test skipped, or that ran no tests at all, checked nothing, whatever the reason (an OS guard, a missing `DATABASE_URL`, a `describe.skip`). Report it `not run (N skipped)`, never passed.
- **One of several.** When one command errors, the others still run and still count.
- **Docs-only diff.** The commands run only when CLAUDE.md or the CI workflow names docs checks (a markdown lint, a link check). Otherwise they SKIP with "docs-only, no docs checks named". The own-inputs check below runs either way: CLAUDE.md is a docs file, and it's where the commands live.

## Pre-existing or new

Only a command that ran and failed goes through this. Rerun it on the merge-base from step 1 and compare:

1. Get a copy of the merge-base. Name it for this run alone, `review-pass-base-<short merge-base sha>-<4 random letters>` (`<base>` below), so a review running in another worktree of the same repo never shares or removes it. Try these in order and say in the verdict which one measured the base. Try each one rather than skipping it because you expect it to fail: a real copy beats reading from git, and the error is what the verdict cites.
   - `git worktree prune`, then `git worktree add --detach "$(git rev-parse --git-common-dir)/<base>" <merge-base>`. Inside the git dir, so it never shows up in `git status`.
   - If `.git` can't be written (a sandboxed shell often makes it read-only), export it instead: `mkdir .<base> && git archive <merge-base> | tar -x -C .<base>`, at the repo root, after the change side has run.
   - If nothing can be written at all, run the base straight from git when the command allows it, for example a shell test script and the files it sources read through `git show <merge-base>:<path>`.

   Never stash or check out the working tree to get the base, and don't tell the user to: the stash is shared with other sessions, and a checkout moves the user's files.
2. Give the base copy its own dependencies whenever the command uses packages: install them there with the same package manager and the lockfile beside the command's manifest in the base copy, then run the same command, with the same environment, from the same folder inside the base copy (its root, or the manifest's folder or CI step's `working-directory` the change side ran it from). Both copies sit inside the repo, and a base without its own install resolves packages from the change's checkout above it (Node walks up the directory tree, an editable Python install points at the change's source), so it would measure the change a second time.
3. Compare:
   - **Tests, by failing test name.** Failing on both sides is pre-existing. Failing only on the change is new, and it blocks.
   - **Audits, by advisory.** Key each finding by its advisory id and package (`RUSTSEC-2024-0336` in `rustls`, `GHSA-...` in `lodash`). A finding the base's output doesn't have is new and blocks, even when both sides fail: the base's failure doesn't cover an advisory this change brought in.
   - **Budgets and sizes, by measured value.** Compare each number the step reports with its limit, keyed by what it measures (a bundle, a route). A timing (startup CPU, a benchmark) varies from run to run: run that step three times on each side, compare the middle values, and treat a difference within either side's spread as no change. Over the limit only on the change is new and blocks. Over on both sides is pre-existing, unless the change's number is higher than the base's: adding to an overrun already there (limit 100 KB, base 120 KB, change 125 KB) blocks too.
   - **Lint and typecheck, by entry.** Key each error by file, rule and message, leaving out the line number, which shifts whenever lines are added above it. An entry in the change's output that the base's output doesn't have is new and blocks, and the verdict names it with its location. Count duplicates: three identical entries on the change against two on the base is one new error. So a change that fixes one old error and adds another still blocks, though the totals match. Code the diff moved (a line removed in one file and added unchanged in another) keeps its base entries: match it under the file it came from.
4. Remove your own base copy afterwards, whatever happened: `git worktree remove --force <path>` for the worktree, `rm -rf .<base>` for the export. Never remove a copy with another run's name.
5. When the base can't be run any of these ways, or its install fails, report what's left as `unclassified: <reason>` and let the user decide. Never count it as pre-existing. One thing still blocks without a base: a lint or typecheck error on a line the diff added, since that line didn't exist before. The exception is a line the diff only moved (the same text appears on a removed line): that one stays unclassified.

## Qualitative lints

After the commands, run the rules in `.claude/lints/` (and, for a client repo, next to the ledger). Matching, the judge, validating a rule against its own examples, and how results land in the verdict are all in [qualitative-lints.md](qualitative-lints.md).

## In the verdict

- **New failures** are blockers, one per failing test or new lint error, attributed to stage 0.
- **Pre-existing failures** get one line each: `pre-existing: test_sync_retry also fails on the merge-base`, or `pre-existing: 11 lint errors, all also on the merge-base`.
- **Not run, platform skips, all skipped, unclassified, or files a command changed** are listed with their reason, and they cap the go/no-go at needs-a-human. Unverified is not passed, and only the user can decide to ship without it.
- **No lint or typecheck** gets its line, plus the follow-up path when one was filed.

## Changes to stage 0's own inputs

Check this on every diff, docs-only included. Compare these files between the merge-base and the review target, using the target's own diff limited to them: `git diff <merge-base> -- <paths>` plus any of them that are untracked for the default working-tree target, `git diff --cached <merge-base> -- <paths>` for `--staged`, `git diff <range> -- <paths>` for a commit range.

- the CLAUDE.md lines that name stage 0's commands,
- the CI workflow steps they come from, and the workflow's triggers, `env:`, `working-directory` and job conditions, which decide whether, where and how a step runs,
- the manifest entries those commands come from (a `scripts` entry in package.json, a Makefile target, `[lints]` or an alias in Cargo.toml),
- each check kind's inputs, as Check kinds (above) lists them, whether or not stage 0 runs that kind this time, and a config file the diff adds as well as one it edits or deletes,
- in a file that holds settings for several tools (`pyproject.toml`, `package.json`, `Cargo.toml`), each part that holds a stage 0 command or one of the inputs Check kinds lists: a `scripts` entry, a `[tool.black]` section or a `jest` key alike,
- a script a stage 0 command runs (`lint.sh`, `test.sh`),
- a qualitative lint rule file, added, edited or deleted.

When the diff changes one of them, list the change in the verdict as needs-a-human and quote it. A change that loosens a check would otherwise pass the check it loosened, and the reviewed agent can't vouch for its own loosening. Test files aren't covered here: implementation-review's test-integrity check owns them.

This section is the one place that says which copy of an input runs. Other files that read an input (qualitative-lints.md, ledger.md, SKILL.md) link here and state no copy rule of their own.

- **An edited input** runs from its merge-base copy (`git show <merge-base>:<path>`), as Which commands reads the commands. Don't run the edited copy (a changed line, a changed script, a changed rule) before the user has seen it: show the change and ask first. On their yes in this run, the edited copy runs too, and its result is reported next to the base's. The base's result is the one Pre-existing or new classifies; the edited copy's is information for the user. On a no, or with no answer, the edited copy is `not run: the diff changes it`, and the change stays needs-a-human either way.
- **An added input** has no merge-base copy, so nothing runs from it until the user's yes; with no answer it's `not run: the diff changes it`.
- **A deleted input** keeps running from its merge-base copy: deleting a check is the loosest edit there is.
- **A renamed or moved input** is a delete plus an add: the old path's merge-base copy runs, and the new path waits like an added one.
- **A qualitative lint rule** follows the same rules: it's validated and judged from the copy chosen here, and its line in the validation record keys on that copy's hash. A rule the diff doesn't touch is judged as it stands. A client repo's rules next to the ledger are outside the diff, so they run as they stand too.
- **With no merge-base**, there's no base copy of anything: every input the diff touches is handled like an added one.
