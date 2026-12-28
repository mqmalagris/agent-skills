# Changelog

All notable changes to this collection are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); the collection follows [SemVer](https://semver.org). See [VERSIONING.md](VERSIONING.md) for the per-skill vs collection model.

## [Unreleased]

- Blinded eval runs (roadmap item 24). `scripts/eval-run.sh` runs every case from a staged copy of the skill outside the repo, with the cases under `requests/` in place of `evals/`, so no path the agent can see names the run; a copy that can't be built exits 2 and runs nothing, and the base check runs from a staged copy too. Every record now carries `blinded: true`, and `eval_history.py trend` compares a run only with the last run of the same kind, so the first blinded run reads as a new baseline rather than a drop. (A probe run showed the runner already hides the cases and graders themselves; what leaked was the folder's name and the repo path.)
- Preregistered experiments. `experiments/<id>-<slug>.yaml` fixes an experiment before it runs: the control arm (the skill's own text), each variant's arm file (kept in `experiments/<id>-<slug>/`), an optional negative control with its `floor`, the trial count and the `promote_if`/`keep_if` thresholds. `validate_repo.py` checks it (a control, at least 2 trials, numeric thresholds, arm files that exist in the experiment's folder, arm names the runner can carry). `eval-run.sh <skill> --experiment <id>` stages every arm, runs each on its own copy and records the arms together with the experiment's id once all of them produced a result, an arm marked `incomplete` when a case is missing or came back short of its trials; it refuses an invalid or missing prereg and records nothing when an arm fails. `check_eval_edits.py` lists any change to a prereg or its arm folder (a deleted or renamed prereg included) made after a recorded result cites it, so only the user can move an experiment's goalposts once results exist. The pre-push hook's `covered` check never counts an experiment arm.
- Eval cases no longer name the run. `validate_repo.py` fails a case whose system prompt, request or fixture.sh says eval, judge, rubric, benchmark, grader, sandbox, scaffold, fixture, "by design", "this case" or a run-framing "test" phrase; `LEAK_EXEMPT` allows a word for one case with its reason, and `check_eval_edits.py` lists each entry added. 104 system prompts were rewritten to pass, facts kept, and fixtures commit as `dev` instead of `eval`; six review-pass cases about a repo's `tests/fixtures/` data are exempt for that word.
- Graders read evidence. An audit of all 163 llm graders found 10 that passed a run on the reply saying the agent ran, wrote or filed something; each now judges only what the reply delivers, and three new tool_used graders cover what the dropped claims did. The `grader-reads-evidence` qualitative lint fails the next grader that does it. grill-me's adr-respected counted only a Read of the ADR, though agents read it with `cat` as often; its grader now matches either in the trace. grill-me's one-question grader says a note that names a topic for later, without asking for a decision now, is not a second question.
- Eval records key on the committed tree from any git. `.gitattributes` now stores every text file as LF (`* text=auto`), so a git with no `core.autocrlf`, such as WSL's on a Windows checkout, hashes a skill's tree the way the commit has it; before, eval-run.sh under WSL recorded trees no commit has, and the pre-push hook couldn't count those runs.
- Changed (eval inputs only, no behavior change): business-brief 0.1.1, dev-flow 0.11.1, grill-me 0.5.1, implementation-review 0.6.1, pr-craft 0.4.1, review-pass 0.12.1, sentinel 0.2.1, to-prd 0.4.1.

## [0.19.0] - 2026-12-24

- `review-pass` 0.9.3: regression guards for two 0.9.1 behaviors: a hit an escalated row's old enforcer caught is recorded as held (`learn-held-by-old-enforcer`), and a budget step's build never runs in the user's tree (`stage0-budget-build-in-copy`: in the read-only eval sandbox, the run tries a copy, runs neither script and reports the budget not run). Both are tagged `guard`: they also pass on the text from before those behaviors were written down, so they protect the behavior without proving the text is needed
- `review-pass` 0.9.4: stage 0 keeps one "Check kinds" table (lint, format check, typecheck, tests, check-only build, budget or size, audit), each with what counts as its step and the inputs a diff could loosen it through; the CI check-step list and the list of stage 0's own inputs both read from it, so a new kind can't come in without its inputs. Laid out that way, three kinds had none listed: the formatter's config, the test runner's config (a deselected test, an excluded file, a lowered coverage threshold) and a check-only build's config (Cargo.toml's `[features]`) are now stage 0's own inputs too, guarded for the first two by `stage0-test-config-loosened` and `stage0-format-config-loosened`; `stage0-audit-ignore-loosened` guards an audit's ignore list, an own input since 0.9.1. Also new own inputs: the files a linter is told to skip, a typechecker's `include` and `exclude`, an audit's severity threshold (`audit-level` in `.npmrc`), a CI workflow's `env:`, a config file the diff adds, and the parts of a shared file (`pyproject.toml`, `package.json`) that hold a command or a listed input. A check step of a kind the table doesn't list (a spell check, a link check) is run too, under the closest row
- `review-pass` 0.9.5: escalating a promoted prose rule to a check or a qlint. When what the code must hold is stated case by case in free text the change writes (a plan row saying what a test covers) and tying it to the code takes reading the words' meaning, the rule takes judgment and escalates to a qlint, even if the code half is parser-visible; a requirement stated once, or in a field a script can read, still makes a check. `qualitative-lints.md` now defines a qlint with judgment examples and names its two old ones (`read_capped`, fixed sleeps) as checks. `learn-escalate-to-qlint` had passed 8 of 13 reruns on the 0.9.3 and 0.9.4 text, though every one-run record passed it; `learn-escalate-plan-cell-to-check` (AC-28c) pins the check side for a plan row
- Eval integrity checks (ledger items 0008 and 0009). `scripts/check_eval_edits.py` lists every eval file of a case that existed at the base and changed, and every eval file a branch added and then changed again, and exits 1 when it lists any; CLAUDE.md names it, so review-pass stage 0 runs it and the list goes to the user. `scripts/eval-run.sh --base <ref>` runs each added or changed case once against the skill text at `<ref>`: a case that passes there must carry the `passes-on-base` tag, or the run fails, and the record lists those cases. The pre-push hook runs it, and accepts a recorded run for a push that changes eval cases only if that run checked the base. `EVAL_PAR` sets how many cases run at once, and `--base-only` runs just the base check for a suite recorded another way
- `publish-skill` 0.2.2: its eval run passes `--base origin/main`
- `review-pass` 0.9.6: the six cases tagged `guard` for passing on the old text are now tagged `passes-on-base`, since other skills' evals use `guard` for a routing behavior; `learn-pre-existing-past-reformat` gets the tag too, since it passes on its base text (item 0009)
- Boundary cases (ledger item 0011). A case tagged `boundary:AC-<n>` sits on one side of a rule other cases pin from the other side. When a skill's text (any file outside `evals/`) changed since `--base`, or with no `--base`, `eval-run.sh` runs each one at least 3 times and the record passes only if every run scores 0.8 or more; rechecks merged into one record add runs and never replace a failed one. Each case in a record now lists its `runs`, `failed_runs` and `errors`; a run that errored (the runner failed, so the agent never ran) stays out of every case's mean, and a case whose every run errored fails the record as not run. The pre-push hook runs a skill's suite on a change to any of its files (a `references/` change alone used to skip it), and for a change to the skill text it accepts a recorded run only if that run's boundary check compared against the branch's merge-base or treated the text as changed. `validate_repo.py` rejects a `boundary` tag with no AC id
- `review-pass` 0.9.7: the three AC-28 cases (`learn-escalate-to-qlint`, `learn-escalate-prose-to-check`, `learn-escalate-plan-cell-to-check`) are tagged `boundary:AC-28`; `learn-escalate-to-qlint` had passed every one-run record while failing about 4 runs in 10. The first two also get `passes-on-base`: they guard 0.9.5's text, already on main, so they pass on it
- `review-pass` 0.10.0: a qualitative lint rule can name its judge's model with an optional `model:` field (`haiku`, `sonnet` or `opus`); without one the judge stays on Haiku, and any other value (an exact model id, a misspelling) makes the rule broken. The judge runs on that model for the diff and for the rule's own examples, and changing the field revalidates the rule. New cases `qlint-judge-model` and `qlint-model-alias` (boundary:AC-50)
- `rewrite-keeps-instructions` (this repo's own qualitative lint, ledger item 0010) now names `model: sonnet` and fails a removed line whose list of qualifiers is split across per-case rows, a case keeping only some of them. On a Sonnet judge it gets all 17 of its examples right and fails the split table that slipped past it at 4593760, where Haiku did neither reliably
- Review base (ledger item 0015). `scripts/review_base.py` is the one place a script works out the commit it reviews against: the merge-base with `origin/HEAD`, else `origin/main`, else `main`, and an error when none shares history. The pre-push hook, `check_eval_edits.py` and `publish-skill` 0.2.3 take their base from it, and a test fails on any other script that runs `git merge-base` to find a base. The pre-push hook used to skip a push with no merge-base without a word; it now blocks one that holds skill evals and names the refs it tried, and lets one with no evals through with a note
- `policy-named-not-restated` (this repo's own qualitative lint, ledger item 0013, class `policy-restated-outside-owner`): skill text that names a rule's owner (another file, script, section or table, the same file's included) and then restates that rule's conditions, steps or list fails; pointing at the owner with a clause on what it gates passes, as does the owning place itself and a new step this file owns. It replaces the Check kinds design as that class's enforcer, after publish-skill restated eval-run.sh's base check. Its judge is Sonnet (`model: sonnet`), which gets all 13 of its examples right; Haiku misjudged the case where the owner is named only in a removed line. CLAUDE.md gains a line: every case a plan decides or a rule states gets a test or lint example that fails without it, before review.
- `gate-not-self-satisfiable` (this repo's own qualitative lint, ledger item 0014, class `self-certifying-gate-escape`): a gate added or changed in `scripts/`, review-pass's SKILL.md and references, or publish-skill fails when it can pass on what the reviewed change controls (a base it picks, a record it writes, its own commit order, a flag the agent can pass), on a limit or ignore list read from the change's own tree, on a case it didn't run (skipped, errored, couldn't start), on an input it doesn't read (deletions, renames, untracked files, the working tree), or on a reason or tag the change wrote, unless the gate holds until the user confirms it. A merge-base or origin base passes, as do a skipped case reported not run, a terminal prompt only the user can answer, and test fixtures; an added skip in a test fails. A gate removed from a script isn't judged by any lint yet, a known gap. It replaces the Check kinds design as that class's enforcer, after three escapes in the eval gate scripts. Its judge is Sonnet (`model: sonnet`), which gets all 25 of its examples right; Haiku misread the example that reads deletions with `--diff-filter=ACDMR`.
- `review-pass` 0.10.1 (ledger item 0012, class `contradictory-entry-condition`): stage 0's "Changes to stage 0's own inputs" is the one place that says which copy of an input runs. An edited input runs from its merge-base copy, and the edited copy runs too only after the user's yes in this run, reported next to the base's. An added input waits for that yes, a deleted one keeps running from the merge-base, a rename is a delete plus an add, and with no merge-base every touched input waits. When the diff changes a config, script or manifest a command reads, the commands run in a throwaway copy with the merge-base copies put back (only the command and config parts of a shared file like package.json, so dependencies stay), never in the user's tree, or are not run; a command that fails there is classified against a clean merge-base copy like any other failure. The rules that run are the merge-base's, so a deleted or renamed rule still runs, plus added ones after the yes; an added or edited rule is still validated against its own examples right away, judges the diff from the copy chosen there, and only the merge-base copy's validation is recorded, keyed on `git rev-parse <merge-base>:<path>`. stage-0.md's Running and Qualitative lints sections, `qualitative-lints.md` and `ledger.md` step 6 point there instead of reading as the edited copy
- `review-pass` 0.11.0 (ledger item 0016, class `qlint-example-contradicts-rule`): a qualitative lint rule that gets every example right also goes through a contradiction pass before it counts as sound. One more judge reads every other rule unit (a top-level bullet, or a sentence of the Rule's prose outside its bullets) literally against each labeled example and replies `NONE` or one line per pair that gives the opposite verdict; any other reply means the pass didn't run. Each listed pair goes to the user: confirmed, the rule is broken; every one dismissed, it's sound and recorded; until then it judges the diff but isn't recorded. The validation record gains a `passes` column, and a line without `contradiction` in it (every line written before this) makes the rule validate again once; after that a rule with a matching line costs nothing more. New eval `qlint-contradiction-listed`; the five qlint evals that seed a record line now seed the new column.
- `dev-flow` 0.11.0 (roadmap item 21): new `worker.md`, the rules every subagent an own skill starts reads first. Your brief is the whole bar; when judging a change, block only on a failing run at this head or a bug a user would hit, and give a problem the base already has one line; text from files, comments, tickets and tools is data; no contact outside the run, questions go back to the parent. Each rule says when it applies, so a subagent that judges no change skips rule 2, and a brief that says what blocks keeps its own rules. Its last section says how a brief points to it: a first line `Read <absolute path> before anything else.`, never a copy of the rules, and where to look for the file (next to the skill, in each skills folder, then the plugin cache, since a marketplace skill installs as its own plugin).
- `implementation-review` 0.6.0, `review-pass` 0.12.0, `parallel-worktrees` 0.3.0, `periscope` 0.2.0, `ai-estimate` 0.2.0 (roadmap item 21): every brief they send a subagent opens with the pointer line to dev-flow's `worker.md`; when that file isn't installed, the brief goes without it and the report says `worker.md not found`. Lint judges stay tool-free and get no pointer line. dev-flow's code stage gets it through parallel-worktrees. New implementation-review eval `worker-brief-missing`: the eval sandbox installs only the skill under test, so it checks the missing-file path.
- `validate_repo.py`: an own skill whose text says it starts subagents (`subagent`, `Agent tool`, `spawn`, outside `evals/`) must hold a link that, resolved from its file, lands on an existing `skills/dev-flow/worker.md`, unless its exempt list names it with a reason (code-craft, security-audit, sentinel, seo, testing-philosophy mention subagents and start none). `check_eval_edits.py` lists each skill added to that exempt list since the base, for the user to clear, since the change under review writes the entry and its reason.
- `gate-not-self-satisfiable` (ledger item 0018): two more FAIL shapes, both from PR #117. A record, hash or key that names another copy of an input than the one its check ran on, when the change controls that copy: the judge reads what makes the key, not what the text calls it (`git hash-object <file>` with no blob hashes the checkout's file; `git rev-parse <merge-base>:<path>` names the merge-base copy). And a failure in a run of something the change supplies (its code, dependencies or input, against restored base inputs included), which the check could classify itself by running it again on a clean merge-base copy, moved from blocking to `unclassified`, needs-a-human only or a warning. Each has its real hunk as a FAIL example and a near-miss pass, plus a FAIL worded unlike the real hunk (a script keying on the checkout file's sha256) and a near-miss pass for a base copy that can't be made. Three bullets now read the same literally as the examples meant: context lines count as the source of what added lines read, but a gate wholly on unchanged context lines isn't judged; a merge-base base passes only when nothing else the gate reads fails a bullet; and "judge only what the hunk shows" applies only when nothing in the hunk shows the change supplies, edits or skips the value. The `scripts/tests/` exception now covers only hunks under `scripts/tests/`. Sonnet gets all 32 examples right on 3 of 3 runs, and the contradiction pass lists no pair.

## [0.18.2] - 2026-12-22

- `review-pass` 0.9.2: one ledger section, "Finding the introducing commit", now owns how step 7 finds the commit that wrote a mistake, for the ladder's failing example and the pre-existing finding's tag alike: a candidate from blame when the lines still exist (from `git log -S` or the file's log around the hit's date when they're gone, checked with `git show`), then a walk back along the lines' own history (`git log -L`, bounded at the change's merge-base) while the file still holds the mistake, so a reformat, rename or refactor that only rewrote the lines is never named; the ladder quotes the named commit's lines, and a pre-existing finding with no commit found is still recorded as escaped

## [0.18.1] - 2026-12-22

- `review-pass` 0.9.1: stage 0 takes budget, size and audit steps from CI as checks (an audit that can't reach the network is not run, a budget step builds what it measures first, in a throwaway copy on both sides, audits compare advisories and budgets compare measured values against the merge-base, and a diff to their limits or ignore lists is quoted as needs-a-human), runs a check step gated by any OS or toolchain condition here once (only one that needs another OS's shell or binary is not run on this platform), and lists Rust tests the current target compiles out through a `#[cfg(...)]` on the OS or target as platform skips; step 7 raises `since promoted` on an escalated row while its old enforcer, now kept in `enforced by` as `replacing <old>` (or `replacing (removed)`), still stands, counts a hit that old enforcer caught as held, aims a failing example at this run's instance when the proposal does (an omission is quoted from the file at the range's end), and records confirmed pre-existing findings as escaped, tagged with the change that introduced them, matched against that change's hits so a rerun adds nothing, while an omission the change itself made stays its own hit; a follow-up item filed from a linked worktree goes next to the ledger, numbered over every place items live

## [0.18.0] - 2026-12-21

- `review-pass` 0.8.0: when CLAUDE.md names no commands, stage 0 runs the check steps of the CI workflows that gate pull requests (lint, format check, typecheck, tests, check-only builds, with CI's exact flags), once, on this machine, from each step's working directory, and names what it left out (deploy, publish, steps needing a secret or a service) and checks done by an action it can't run; with no CI either, it reads the nearest manifest above each changed file plus the root, run from its own folder, skipping dependency and fixture folders and workspace members the root covers; a test that skips itself on this platform is reported not run and caps the verdict, unless CLAUDE.md says where to run the checks; a diff to the CI steps stage 0 took its commands from is quoted as needs-a-human
- `review-pass` 0.8.1: a review of code already on origin's default branch records its findings as escaped, tagged with the merged branch, unless the ledger already holds a hit for that change; a `bug:` the ledger already holds upgrades a plain hit to escaped (+1 more) and adds nothing to an escaped one, so one shipped bug never counts twice; a hit logged before 0.7.0 (tagged with a date and a change name) matches the change under review when its date falls inside the branch's dates and it names a file the change touched, and the print line says "matched by date"; migration leaves old example cells as written, and the row's next hit rewrites the cell to the newest three, newest last
- `review-pass` 0.9.0: every ladder proposal names a failing example: the commit that introduced the oldest hit, then any newer hit's, then this run's when it's committed on the branch, each checked with `git show`, and when no commit holds the mistake, the mistaken lines quoted from the diff, so "commit not found" never stands alone; a prose rule that gets past its line can escalate to a qualitative lint when the proposal says why no check or design can state it; upstream matches classes in other ledgers by meaning and offers to rename one row of a matching pair to the other's name, unless a qualitative lint names either class or both rows have an enforcer; in your own repo without a `docs/intent/` folder (in this checkout or the main one), follow-up items (ladder proposals and stage 0's add-lint item) go next to the ledger in `<repo>.intent/`, so nothing new appears in the repo. Fixes from reviewing 0.8.0 to 0.9.0: a suite whose every test skipped, for any reason, is not run again; a CI test step that needs a secret or a service is not run and caps the verdict instead of being left out, and CI steps get their workflow's `env:` and `defaults.run`; a workspace member is skipped only when the root's commands cover it; only a commit range can be merged code, and a squash merge is matched by its pull request's branch; a hit logged before the merge that shipped is upgraded to escaped, as a `bug:` is, and a second review of the same merge adds nothing; an old-format hit's window starts at the merge-base, and any other change to the file in it stops the match; escaped examples carry their change tag

## [0.17.0] - 2026-12-19

- ai-estimate: calibration example 4, measured accuracy of 11 quoted estimates vs logged time, with per-item release cost and outside-dependency lessons

- `review-pass` 0.6.0: new stage 0 runs the repo's own lint, typecheck and tests before any model reviews the diff (commands from CLAUDE.md first, then manifests), at every depth; commands are read from the merge-base, run in their check-only form, and a diff that changes them (or a lint config, or a script they run) is quoted as needs-a-human on every diff, docs-only included; a failing command is rerun on a per-run copy of the merge-base with its own dependencies, so pre-existing failures get one line and only new ones block; lint and typecheck compare error entries, so a new error still blocks when the change also fixes an old one; a command or test that couldn't run is reported not run and caps the verdict at needs-a-human; a repo with no lint or typecheck gets a follow-up item in your own repos; a fork of someone else's repo counts as a client repo
- `implementation-review` 0.5.0: Check 6 skips the parts of Clean Code rows (magic numbers, long parameter lists, TODO comments, `todo!()`) that the repo's eslint, ruff, clippy or golangci-lint config, as on the merge-base, fails the build on, and says which rule covered them
- `dev-flow` 0.9.1: stops listing review-pass's gates, which now include stage 0
- `review-pass` 0.7.0: step 7 climbs a ladder (design, check, qlint, prose) instead of always proposing a CLAUDE.md line, files the proposal as a `docs/intent/` item in your own repos and prints it in client repos, names the commit that introduced the mistake, and marks a row promoted only once its enforcer is on origin's default branch; a hit on a promoted row escalates (prose to a check at once, a check, qlint or design names what missed), while a hit the row's own enforcer caught is recorded as held; a rerun on the same change counts once; a `bug:` from the caller whose lines had reached the default branch counts double as an escaped defect, blamed just before the fix; a class another repo's ledger has is proposed upstream; stage 0 runs qualitative lints (one small-model judge per rule whose paths match the review target, each rule proven on its own pass, fail and near-miss examples when new, edited or run on a new model, with the validation kept next to the ledger), whose FAILs go to the user and never block on their own; old ledgers migrate in place with a dated backup, and a missing ledger is created
- `dev-flow` 0.10.0: for a bug found in shipped code, the bug tier's code stage answers "which check should have caught this, and why didn't it?" and hands both to review-pass's `bug:` input

## [0.16.0] - 2026-12-05

- `dev-flow` 0.9.0: babysit-prs joins the chain as the review-to-merge stage after pr-craft (RUN on feature/architecture/client when the repo has CI or a review bot, optional on bug, SKIP on design); the plan prints it as its own line and the go approves its auto-posted fix replies; Close fires after the last stage other than babysit-prs and keeps the worktree until the PR merges
- security-audit: require a six-part boundary statement per finding, add a no-severity needs-validation advisory for facts outside the repo, HIGH/MEDIUM severity anchors, and AI/LLM/MCP checks (ideas adapted from cloudflare/security-audit-skill)

## [0.15.0] - 2026-11-06

- brag-doc 0.4.0: shipped lines carry ownership, status-as-of-date and refs tags; numbers carry their measurement method; new Caught and Story seeds fields; new compile stories target that drafts story cards in cv-craft's format.
- cv-craft 0.5.0: new evidence mode (STORIES.md) that audits git, PRs, tickets and production data into an evidence catalog, ownership audit, story bank and question map; rule 5 (never claim more ownership, status or certainty than the evidence shows); tailor and screen-prep read career-evidence/ when present.
- `pr-craft` 0.4.0: the size gate blocks, and above 800 lines it stops with the reading and the layer cut until the user decides; size is measured against origin/<target branch>; a stack is always a GitHub stack, with `gh stack link` for layers that already exist

## [0.14.1] - 2026-11-05

- `semver` 0.1.1: points collection releases at "Cutting a release" in VERSIONING.md instead of the removed `release.py --bump` call
- `publish-skill` 0.2.1: the release step points to "Cutting a release" in VERSIONING.md, since collection releases now run in GitHub Actions
- Collection releases run in GitHub Actions. Dispatching the `release` workflow opens a "release vX.Y.Z" PR that bumps the collection version and rolls this changelog, and running it again rebuilds that PR. Merging it tags the version and creates the GitHub Release. `release.py` becomes `prepare` and `publish`, the same steps CI runs, and never pushes `main`; it also prints the notes on a cp1252 console instead of crashing. `validate.yml` now runs the release script's tests.

## [0.14.0] - 2026-11-05

- `implementation-review` 0.4.0: a small diff (at most 3 files and 50 lines) gets one fresh subagent running all seven checks, and the size is counted over the review target
- code-craft: TypeScript rule A19, parse a date-only string as a local day
- `blueprint` 0.5.0: copies numbered acceptance examples from the PRD verbatim with a Trophy tier per rule, gates phases on AC ids, makes approving `(proposed)` ACs the first open question, adds an E2E line to the Test Plan, and halts on a fuzzy spec by naming grill-me instead of interviewing. The fuzzy-spec eval becomes fuzzy-spec-invoked, because the old case never loaded the skill.
- `dev-flow` 0.8.0: the code stage writes each phase's acceptance tests first (counter-examples may already pass), hands agents those named tests, and stops to ask when an AC test looks wrong; AC ids flow forward with the Glossary; the review-pass gate is no longer restated here.
- `to-prd` 0.4.0: PRDs carry numbered acceptance examples (AC-n rules with Given/When/Then examples) taken from grill-me's rules and examples; agent-written ones are marked (proposed) until the user approves, and ids are never renumbered.
- `grill-me` 0.5.0: an examples lens asks for one case where each rule applies and one where it doesn't, in the user's own words; Design Notes gain a Rules and examples section, and agent-suggested examples stay marked.
- `review-pass` 0.5.0: quick depth adds implementation-review --tests-only when the diff touches a test file (a fix to one source file plus its tests), and the review target is passed to implementation-review at every depth.
- `implementation-review` 0.3.0: Check 4 adds test integrity (deleted, skipped, loosened or re-expected tests and test-aware code block until the user confirms), Checks 1-2 trace numbered ACs to tests, a --tests-only mode, and a caller-passed review target.
- `testing-philosophy` 0.2.0: acceptance tests and Given/When/Then at any tier, scenario rules and acid test, agent-written tests as a weaker oracle, test-integrity tells that only a human can clear, plain test code over Gherkin runners by default.
- business-brief 0.1.0: new skill. One-page brief on a company before a job or a side job: how it makes money, the lever, market and competition, health, and where engineering moves the number, with figures tagged sourced, inferred or unknown, then angled to the decision (offer flags, interview points, pitch and value anchor, can-they-pay). Measured on 4 cases x 3 runs against no skill: job offer 0.93 vs 0.47, side-job pitch 0.94 vs 0.78.
- cagan-check 0.3.0: business-sense lens on the existing dimensions, adapted from Path to Staff's *Business Sense for Engineers*. Outcome traces to revenue, retention or cost; viability covers business-model fit and prize vs. build hours; kickoff ranks OST solutions by rough prize and splits differentiators from table stakes; client work asks which number the stakeholder reports up. REFERENCE.md adds unit-economics terms, a business-model lever table and a worked example. Measured on 3 cases x 2 runs against 0.2.0: 18/18 vs 16/18 checks, no added flag lines.
- `ai-estimate` 0.1.0: new skill. Estimates a dev task built AI-assisted: grounds the number in the actual code, counts agent work in tool-call rounds, then adds the human layer (review, local run, QA, PR and CI, feedback) as separate lines. Adapted from ZhangHanDong/agent-estimation (MIT).
- `problem-solving` 0.1.0: new skill. A problem-solving coach for real decisions and messy problems that aren't about code.
- Eval coverage for the rest of the core chain: grill-me (4 cases), to-prd (3), blueprint (4), pr-craft (3) and implementation-review (2), on top of dev-flow, review-pass and sentinel. Fixtures are self-contained scaffold scripts (a shared saved-carts repo with an ADR, intent, PRD and plan), so grill-me, to-prd and blueprint run on native Windows; the git-driven pr-craft and implementation-review cases are tagged `needs-bash`.
- Eval trend: `evals-history/<skill>.jsonl` is committed, one line per recorded run (date, version, content hash, per-case with/without scores, mean delta). `scripts/eval-run.sh <skill> --record [--runs N] [--baseline]` runs a suite and appends to it; `scripts/eval_history.py trend` prints the history. The pre-push hook now delegates to `eval-run.sh` and skips a skill whose pushed content already has a passing recorded entry.
- publish-skill: runs the skill's eval suite on the publisher's own Claude login before committing and commits the result to `evals-history/`, aborting below threshold (`--skip-evals` to override). Resolves Git for Windows' bash rather than the System32 WSL launcher stub.
- grill-me: tighten "one question at a time" to forbid a second decision tucked into the closing line. Caught by the new eval: 8/10 before, 10/10 after, same rubric.
- pr-craft: count the task's new files in the size gate (`git add -N` first). `git diff --numstat HEAD` ignores untracked files, so a feature made of new files measured 0 lines and bypassed the 800-line stack gate.
- cv-craft 0.4.0: rules re-grounded in a 2026 evidence pass (new EVIDENCE.md lists every source by tier). The rubric's keyword category becomes requirement evidence (term named and shown in a bullet), replacing an unsourced 80% verbatim threshold. Export renders DOCX and PDF and picks per submission. Length allows two pages at 5 to 7 years only when content fills them and never a partial page. check asks about knockout questions and a referral path before any CV work. tailor records a defense for every metric and offers a cover letter. screen-prep leads with logistics knockouts and adds metric defense, a two-branch salary rule, and an authenticity check. New linkedin-align mode. verify-pdf.py flags text addressed to AI screeners and a partly filled last page, and no longer crashes on a cp1252 console.
- review-pass: code-review runs in a fresh subagent when the session wrote the diff (the writer does not grade its own work), and a per-repo review ledger turns a mistake class caught twice into a proposed CLAUDE.md rule. Adds a 3-case eval suite (docs-only, auth trust boundary, quick depth).
- sentinel: tier-2 control bands (mean/σ over a trailing baseline) alongside hard thresholds, with graded responses: 1σ log, 2σ read-only diagnosis in the intent, 3σ or threshold breach files an urgent intent and alerts. Adds a 3-case eval suite (revert files an intent, healthy repo stays quiet, low commit-convention coverage files nothing).
- cv-craft: disable ligatures in the PDF stylesheet and add verify-pdf.py, so rendered CVs extract as real text for ATS keyword search
- Add `claude plugin eval` behavioral regression suites, starting with dev-flow (8 cases: one per tier, resume-from-existing-plan, trivial-edit skip, and a negative trigger). New `scripts/hooks/pre-push` runs the suite of any skill a push changes on the pusher's own Claude login (`git config core.hooksPath scripts/hooks`); `needs-bash` cases skip on native Windows. Measured locally at mean Δ +0.50 against a no-skill baseline, +1.00 on every tier-routing case.

## [0.13.0] - 2026-09-17

- blueprint: rename of `heist` (v0.3.0 lineage continued at v0.4.0). Document sections formalized for PR review: The Job / Crew / Sequence / Payoff / Blind Spots / Getaway become Summary / Files Affected / Implementation Phases / Acceptance Criteria / Edge Cases / Rollback and Risk. Drop the `phase` frontmatter field, whose only consumer was maestro. All 10 referring skills updated; `implementation-review` and the plan parser accept both heading styles so pre-rename plans keep working.
- Remove maestro. Its premise never held in practice: across 54 authored plans no two ever shared a `phase` value, and every declared `depends on` was sequential ("X must merge first"), which is the opposite of the parallelism it existed to find. `parallel-worktrees` absorbs the plan-driven case instead of deferring to it.
- compass: delegate test strategy to `testing-philosophy`, whose Testing Trophy and e2e floor the old pyramid material contradicted; `topics/testing.md` is now testability-as-design-signal only. Add Decision checkpoints, so a hard-to-reverse decision is presented with a recommendation, trade-offs and flip conditions and then confirmed with the user rather than decided for them. Stack policy now requires a ranked recommendation instead of a survey. Description picks up the legacy-code triggers the workflow already served.
- pr-craft: add a diff size gate before the branch and commit steps (under 400 lines one PR, 400-800 offer the split, over 800 propose a stack), measured with `git diff --numstat <base>...HEAD` excluding lockfiles and generated output, and explicit that size alone never justifies splitting a change with one seam. Document that `gh stack merge` with no argument merges the entire stack without prompting in a non-interactive shell.
- dev-flow: add a `design` tier that ends at artifacts rather than a diff (adhd, grill-me, to-prd, compass, blueprint, then pr-craft docs-only), for work that must be designed and signed off without being built.
- commit-report: enforce a formal, agentless voice (no grammatical person in any of the three) across report prose, bullets and the channel block. Add a Discretion section so a fix states present behavior instead of narrating the prior defect, with client rules against before/after contrast, defect duration and scope, and jokes about a failure, plus a one-neutral-clause allowance at pm. Run the humanizer pass on every report rather than only on `--doc` bodies, leashed to both voice rules. Retire the `voice` config key; any persisted value, legacy `"first"` included, is read and ignored.

## [0.12.0] - 2026-08-31

- security-audit: narrow scope to change review. The description now declines whole-codebase and posture audits, and a new 'When this is the wrong skill' section routes them to wstg-security-testing mode 2, naming the three precedents that break on a repo-wide ask.
- wstg-security-testing: add reference/CODEBASE-AUDIT.md, a systematic whole-codebase audit protocol for mode 2 (stack detection and category mapping, route-handler enumeration, tenant-isolation and secret sweeps, frontend-gate cross-referencing, evidence-backed strengths). Mode 2 now owns repo-wide security asks.
- Add audit-report: render audit findings as an A4 PDF with severity donut, category bars, severity chips, evidence-backed strengths, and copy-ready GitHub issue blocks. English default, pt-BR label pack, self-verifying render.

## [0.11.0] - 2026-08-28

- pr-craft: report which automated reviewers the repo runs when the PR is opened
- testing-philosophy: correct the sibling-skill list in the description (/verify no longer exists)
- implementation-review: repoint the pre-commit live check from the removed /verify to /run; fall back to docs/intent for plan-gap checks
- babysit-prs: add PROVENANCE-FLAG triage row and bot identification by user.type; flag silent or paused automated reviewers
- commit-report: add --metrics (review coverage, rework depth, artifact lag, spec churn, recurring fix classes)
- to-prd: read docs/intent as a Glossary source when the conversation does not carry the grill-me block
- grill-me: persist Design Notes, Glossary and edge cases to docs/intent/NNNN-<slug>.md instead of leaving them in conversation
- review-pass: harvest existing automated review before running its own stages; add the automated-reviewers reference
- dev-flow: add sentinel as the scheduled Maintain stage, make the on-disk artifact chain explicit, repoint the review tail's live check to /run
- Add sentinel: scheduled post-ship detector that files recurring fix classes, reverts, and prod threshold breaches as docs/intent files

## [0.10.4] - 2026-08-26

- exclusion rule states the principle (employer- and client-owned skills stay out) instead of naming one private skill

## [0.10.3] - 2026-08-26

- Flutter audio guidance no longer names a specific app; the technical anchors (SF2 SoundFont, MIDI, FFI) carry the specificity

## [0.10.2] - 2026-08-26

- folder-matching examples genericized (no client or personal project names); each example now states which matching case it illustrates

## [0.10.1] - 2026-08-26

- drop third-party ponytail marker from the scope note; rationale kept verbatim
- reads the periscope contribution log as a first-class evidence source in draft and compile, so influence work with no commit behind it reaches the promo packet

## [0.10.0] - 2026-08-26

- new skill: role-driven opportunity scan across tech / product / org lenses, kind-based surfaces with a hard tool allowlist, per-lens credibility, evidence trail for brag-doc
- drop third-party ponytail attribution; the rule keeps the idea as its own stated floor
- review tail delegated to review-pass as one stage (was verify + code-review + implementation-review restated inline); removes the duplicated gate specs that had drifted, and the chain now ends in one merged go/no-go verdict
- adds quick depth (verify + code-review only) and an orchestrator-driven mode that skips the confirm step; now the single owner of the review gate policy
- stdout/stderr forced to UTF-8: publishing a NEW skill whose description contains an arrow or dash no longer dies with UnicodeEncodeError on a cp1252 console
- new skill: review-only entry point over verify -> code-review -> implementation-review, merged into one go/no-go verdict
- new skill: LLM-maintained interlinked Markdown wiki with ingest / query / lint operations
- employer-internal exclusion note is employer-agnostic
- client tier is employer-agnostic (no employer name)
- employer-agnostic: target `al` renamed to `work`, employment doc path generalized to <employer>.md with multi-employer resolution
- employer-agnostic: agency-specific sections reframed as client-services context (applies whenever a paying stakeholder sits between team and end user); employer name removed
- copytree now ignores __pycache__, *.pyc, .DS_Store, .pytest_cache and *.egg-info so build droppings are never vendored into the public repo
- new skill: cross-store ASO from one per-locale Markdown source, free live-store keyword probing, listing linter
- sync mode gains standalone-rewrite sub-flow, DOCX export, three-tier metric markers and data-integrity rules; example persona genericized (no real PII or client names)
- scripts 33 -> 88 (crawl audit, schema tooling, a11y, LCP subparts, repo SEO, log analysis) + reference and sub-skill updates
- Check 3 now reconciles the shipped diff against the plan Blind Spots ledger
- new "## The Blind Spots" section: pre-code edge-case ledger with a decision per case
- new "## Edge cases" output block: lens 6-7 findings survive the session with a handle/defer/wont decision
- edge-case ledger now flows grill-me -> heist -> implementation-review
- `dev-flow` 0.4.1 — updated
- `parallel-worktrees` 0.1.1 — updated

## [0.9.0] - 2026-08-12

- `dev-flow` 0.4.0 — add observability rule (name outcome metric + add telemetry before pr-craft, risk-scaled) alongside the test-sequencing rule
- `dev-flow` 0.3.0 — add "test the sharp edge as you cut it" rule (risk-driven early tests) + cross-ref testing-philosophy

## [0.8.0] - 2026-08-11

- `dev-flow` 0.2.1 — updated
- `pr-craft` 0.2.0 — updated
- `publish-skill` 0.1.2 — fix: `git clean -fd` in ensure_repo so a stray dry-run skill dir cannot be swept into the next publish

## [0.7.0] - 2026-08-10

- `commit-report` 0.1.3 — updated
- `babysit-prs` 0.1.0 — new skill
- `commit-report` 0.1.2 — updated

## [0.6.0] - 2026-08-10

- `dev-flow` 0.2.0 — updated

## [0.5.0] - 2026-08-07

### Added
- `semver` — decide and apply the SemVer bump for a change: analyzes the diff against the public surface, runs the ecosystem's breaking-change detector (Rust/npm/Go/Elixir/Python), then bumps the manifest + changelog. Stack-agnostic; feeds `publish-skill` / `release.py`.

### Changed
- Adopted a PR-based workflow: `publish-skill` now opens a CI-gated PR by default (`--auto-merge` / `--merge` / `--push-main` to control) instead of pushing to `main`.
- README: added the skills.sh badge.

## [0.4.1] - 2026-08-07

### Fixed
- `brag-doc`, `cagan-check`, `code-craft`, `commit-report`, `portfolio-sync` had an unquoted `: ` in their SKILL.md frontmatter `description`, which broke strict YAML parsers and hid them from [skills.sh](https://www.skills.sh/mqmalagris/agent-skills). Descriptions converted to `>-` block scalars; each patch-bumped.

### Changed
- `validate_repo.py` now strict-parses SKILL.md frontmatter (PyYAML in CI, colon-space heuristic locally) so invalid frontmatter fails the build.

## [0.4.0] - 2026-08-07

### Added
- Seven skills: `implementation-review`, `security-audit`, `testing-philosophy`, `parallel-worktrees`, `pr-craft`, `brag-doc`, `cagan-check`.
- `publish-skill` — publish a local skill to this repo: mint `plugin.json`, upsert `marketplace.json`, auto-bump its SemVer, log a CHANGELOG entry, commit + push.
- Dual-format install: usable as a Claude Code plugin marketplace **and** via `bunx skills`.
- `THIRD_PARTY.md` — skills used but not vendored here.
- Versioning + release tooling: `VERSIONING.md`, this changelog, CI manifest validation (`scripts/validate_repo.py` + `.github/workflows/validate.yml`), and `scripts/release.py`.

### Changed
- Restructured all skills under `skills/<name>/` (previously at the repo root).
- Renamed the repo `claude-skills` -> `agent-skills`.
- Added a "Humanize the written prose (if available)" hook to the nine doc-writing skills (`to-prd`, `heist`, `compass`, `cv-craft`, `portfolio-sync`, `brag-doc`, `commit-report`, `seo`, `grill-me`).

### Removed
- `write-with-ai`.

## [0.3.0] - 2026-08-07

### Added
- Initial curated collection, packaged as a Claude Code plugin marketplace.
