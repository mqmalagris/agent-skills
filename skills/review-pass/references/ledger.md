# The review ledger

review-pass owns the ledger and everything below. Other skills name review-pass instead of restating it.

The ledger is the repo's rule table. Each row is one mistake class: how often it has happened, and what, if anything, now stops it from happening again. A rule counts as enforced only when something in the repo enforces it. A CLAUDE.md line is the weakest such thing, and a hit on a class that "has a rule" is the signal that the rule isn't holding.

## Where it lives

`~/.claude/review-ledger/<repo>.md`, where `<repo>` is the main checkout's folder name: the parent folder of `git rev-parse --path-format=absolute --git-common-dir`. Don't use `--show-toplevel`. Inside a dev-flow worktree that returns the worktree's slug, and the run would start a second ledger nobody reads.

It lives outside the repo on purpose: a log of a client codebase's recurring mistakes is not something to commit into their history. Qualitative lint rules for a client repo live next to it (see [qualitative-lints.md](qualitative-lints.md)).

## Format

```
# Review ledger: <repo>

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
```

- **class**: a short kebab slug naming the pattern (`check-then-act-outside-transaction`), never a file or line. Reuse an existing class when it's the same mistake in a new place: a ledger full of near-duplicate classes never reaches a count of two.
- **count**: hits. An escaped hit counts 2.
- **example**: the hits, newest last, each as `<file>: <what went wrong>`, separated by `; `. Keep the cell readable: past three hits, drop the oldest. An escaped hit is tagged `[escaped]` and names the check that should have caught it.
- **status**: `watching`, `proposed:<level>` or `promoted:<level>`, where level is one rung of the ladder: `design`, `check`, `lint` or `prose`.
- **enforced by**: empty while watching. Otherwise the enforcer, planned (`proposed`) or found (`promoted`):

  | Level | enforced by |
  |---|---|
  | design | `design:<module>`: the one place the write or call can happen |
  | check | `test:<name>`, `lint:<rule-id>` (a deterministic lint rule), `type:<name>` |
  | lint | `qlint:<id>`: a qualitative lint rule file |
  | prose | `CLAUDE.md`, or the other prose file or skill that holds the line (`AGENTS.md`, `code-craft ts A19`) |

- **promoted on**: the date the row became `promoted:<level>`.
- **since promoted**: hits since that date. Anything above 0 means the enforcer isn't holding.

## Step 7, in order

1. **Migrate** an old-format ledger (below).
2. **Flip** each `proposed:<level>` row whose enforcer now exists in the repo to `promoted:<level>`, with today as `promoted on` and `since promoted` 0. Look for the `enforced by` reference itself: the lint rule id in the lint config or a local rule file, the test or type name in the source, the qualitative lint file, the CLAUDE.md line, or for `design:` the module, with the old way of doing it gone. Not found means the row stays `proposed`.
3. **Record** the hits: each confirmed blocker or should-fix (not nits, not bot findings you rejected), each qualitative lint FAIL the user confirmed (on the rule file's `class`), and the bug a caller passed in with `bug:` (Escaped defects, below). Raise the count, set last seen, and add the example. The same class hit several times in one run counts once. On a promoted row, also raise `since promoted`.
4. **Propose**, per the ladder and escalation rules below.
5. **Update `validated-with`** on each qualitative lint rule stage 0 validated with a new model id and found sound ([qualitative-lints.md](qualitative-lints.md)). A rule file in your own repo is a tracked file, so it goes in the same ask as this step's other writes into the repo.
6. **Print** one line: `ledger: recorded N, proposed P, promoted K, escaped E`. Add any rows the migration couldn't read, any proposal still waiting on its follow-up item, and any `validated-with` updated.

Steps 1, 2 and 5 run whenever there's something for them, even on a clean verdict; steps 3 and 4 only when there's something to record. Reread the ledger right before writing it.

## The ladder

A hit that leaves a `watching` row at count 2 or more gets one proposal: a second hit from a separate review-pass run, an escaped first hit (it counts 2 on its own), or the next hit on an old row migrated at a higher count. Try the levels strongest first and propose the first one that works:

1. **design**: make the mistake impossible to write. One module owns the write, a type can't be built wrong, the unsafe call isn't exported.
2. **check**: a test, a deterministic lint rule or a type check that fails on the mistake.
3. **lint**: a qualitative lint, for a rule a judgment can state but no parser can ([qualitative-lints.md](qualitative-lints.md)).
4. **prose**: a CLAUDE.md line, only when nothing above can catch it, for example a process rule about how a fixture was produced.

The proposal names the class, the level, both hits (the example cell and this run), why each stronger level doesn't work, the planned `enforced by`, and the past commit the new check must fail on. Find that commit with `git log --format=%h -S '<snippet>' -- <file>` (or `git log -- <file>` around the earlier hit's date) on the earlier hit's file. When none turns up, write "commit not found" and leave it for the follow-up.

- **Your own repo** (step 1 of the protocol decides): show the proposal and offer to file it as `docs/intent/NNNN-<class>.md` (the next free NNNN). On a yes, write it and set the row to `proposed:<level>` with the planned `enforced by`. A prose proposal skips the item: on a yes, write the CLAUDE.md line and set the row to `promoted:prose`, enforced by `CLAUDE.md`, promoted on today, since promoted 0.
- **A client repo**: print the proposal in the verdict and write nothing into the repo, not even a CLAUDE.md line; the user carries it through the client's own review. The row still goes to `proposed:<level>`, since the ledger lives outside the repo, and flips when the enforcer shows up.
- **Declined**: the row keeps its status, and its next hit proposes again.
- **Pending**: a hit on a `proposed:<level>` row raises the count but makes no new proposal. The print line names the waiting item.

## Escalation

A hit on a promoted row means its enforcer didn't hold:

- **`promoted:prose`**: propose a check (or a design change) right away. The CLAUDE.md line was there and the mistake happened anyway. Re-proposing or rewording the line is not escalation.
- **`promoted:check`, `promoted:lint` or `promoted:design`**: name the enforcer that missed it and why it missed (a test that lists routes by hand doesn't see a new route), then propose widening it or moving one level up.
- Before escalating, confirm the enforcer still exists. If it's gone, the row goes back to `proposed:<level>`, and the proposal says the enforcer was removed.

An escalation proposal is filed or printed like a ladder proposal. Once filed, the row reads `proposed:<new level>` with the new planned enforcer, and `promoted on` and `since promoted` keep their values until the flip resets them.

## Escaped defects

An escaped defect is a bug whose lines had already reached origin's default branch. It counts double, because every check in the chain missed it.

- **Input**: a caller passes `bug: <what was wrong>; should have caught it: <check>`. dev-flow's bug tier does; a user reviewing a fix by hand can too.
- **Git decides.** Take the lines the fix deletes or changes, or the hunk's context lines when it only adds lines. When the fix is uncommitted, those are the base side of `git diff HEAD`, and you blame them at `HEAD`; when it's committed on the branch, they're the base side of `git diff <merge-base>`, and you blame at the merge-base. Blame with `git blame -L <a>,<b> <rev> -- <file>`. The bug escaped when a blamed commit is on origin's default branch: `git merge-base --is-ancestor <commit> origin/HEAD` (fall back to `origin/main` or `origin/master` when `origin/HEAD` isn't set). A line that doesn't exist at that revision (a file the fix creates) has no history to blame, so it doesn't count. With no origin, git can't tell: record an ordinary hit and say why.
- **Record**: the count goes up by 2, and the example reads `[escaped] <file>: <what was wrong> (should have caught it: <check>)`. A bug in lines the same branch added earlier, so the blamed commits aren't on the default branch, is an ordinary hit: count up by 1, no tag.

## Migration

The old format has six columns ending in `status`; match the header case-insensitively (`Class`, `Count` turn up too). On the first write:

1. Copy the file to `<repo>.md.<YYYY-MM-DD>.bak`, never overwriting an existing backup (add `-2` when that name is taken).
2. Rewrite the header with nine columns and give every row the three new cells. Pad any short row.
3. Convert each status:
   - `watching` stays `watching`, whatever its count. Its next hit proposes through the ladder.
   - `promoted` and `promoted (<note>)` become `promoted:prose`. `enforced by` is the prose place the note names (`CLAUDE.md` for "repo CLAUDE.md", or `AGENTS.md`, a skill reference such as `code-craft ts A19`, a doc path), defaulting to `CLAUDE.md`, with any ticket or PR reference kept in parentheses. `promoted on` is the note's date if it has one, else the migration day. `since promoted` is 0, because hits since promotion weren't tracked.
   - Anything else stays as written and is listed in the print line as unmigrated.
4. **Backfill**: each old promoted row at 5 or more hits gets one escalation proposal now, all in one bundled list with one ask. Rows under 5 get none. This happens only during migration, so it never repeats.

## Upstream

The same class in two or more repos' ledgers is proposed upstream as a rule in the skill that owns that area (a language idiom to `code-craft`, a review blind spot to `implementation-review`). Name the target file and draft the line; don't edit the skill in this run.
