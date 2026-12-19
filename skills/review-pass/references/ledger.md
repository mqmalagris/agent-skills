# The review ledger

review-pass owns the ledger and everything below. Other skills name review-pass instead of restating it.

The ledger is the repo's rule table. Each row is one mistake class: how often it has happened, and what, if anything, now stops it from happening again. A rule counts as enforced only when something in the repo enforces it. A CLAUDE.md line is the weakest such thing, and a hit on a class that "has a rule" is the signal that the rule isn't holding.

## Where it lives

`~/.claude/review-ledger/<repo>.md`. `<repo>` names the main checkout, so a run inside a worktree finds the same file. Take `git rev-parse --path-format=absolute --git-common-dir`: when its last folder is `.git`, `<repo>` is the folder above it; otherwise (a submodule's `.git/modules/<name>`, a bare repo's `<name>.git`) it's that last folder's own name, without a `.git` suffix. Don't use `--show-toplevel`: inside a dev-flow worktree it returns the worktree's slug, and the run would start a second ledger nobody reads.

When the file doesn't exist, create it with the header below. It lives outside the repo on purpose: a log of a client codebase's recurring mistakes is not something to commit into their history. A client repo's qualitative lint rules, and the record of which rules were validated, live next to it ([qualitative-lints.md](qualitative-lints.md)).

## Format

```
# Review ledger: <repo>

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
```

- **class**: a short kebab slug naming the pattern (`check-then-act-outside-transaction`), never a file or line. Reuse an existing class when it's the same mistake in a new place: a ledger full of near-duplicate classes never reaches a count of two.
- **count**: hits, as Record (below) counts them.
- **example**: the hits, newest last, each as `<file>: <what went wrong> (<branch>@<merge-base short sha>)`, separated by `; `. Keep the newest three: three show the pattern, and more make the row unreadable. Write a `|` inside any cell as `\|`, or it splits the row.
- **status**: `watching`, `proposed:<level>` or `promoted:<level>`, where the level is one of the ladder's: `design`, `check`, `qlint` or `prose`.
- **enforced by**: empty while watching. Otherwise the enforcer, planned (`proposed`) or found (`promoted`):

  | Level | enforced by |
  |---|---|
  | design | `design:<module>`: the one place the write or call can happen |
  | check | `test:<name>`, `lint:<rule-id>` (a deterministic lint rule), `type:<name>` |
  | qlint | `qlint:<id>`: a qualitative lint rule file |
  | prose | `<file>: "<the line's first words>"`, for example `CLAUDE.md: "Every query on tenant data"`, or a skill reference such as `code-craft ts A19` |

- **promoted on**: the date the row became `promoted:<level>`.
- **since promoted**: hits since that date that got past the enforcer. Anything above 0 means it isn't holding.

## Step 7, in order

1. **Repair**: migrate an old-format ledger (below), and pad any row shorter than the header with empty cells; an older install can leave one.
2. **Flip** each `proposed:<level>` row whose enforcer has reached origin's default branch to `promoted:<level>`, with today as `promoted on` and `since promoted` 0. Look for the `enforced by` reference there, not in the working tree: `git grep -n -F -e "<reference>" origin/HEAD` (fall back to `origin/main` or `origin/master` when `origin/HEAD` isn't set, and to the merge-base when there's no origin). The reference is the lint rule id in the lint config or a local rule file, the test or type name in the source, the qualitative lint file, the prose line's words, or for `design:` the module, with the old way of doing it gone. An enforcer that exists only in the diff under review hasn't merged, and the change under review can't vouch for itself. Not found means the row stays `proposed`.
3. **Record** the hits: each confirmed blocker or should-fix (not nits, not bot findings you rejected), each qualitative lint FAIL the user confirmed (on the rule file's `class`), and the bug a caller passed in with `bug:` (Escaped defects, below). For each, raise the count by 1, set last seen and add the example, except:
   - **Once per run.** The same class hit several times in one run counts once.
   - **Once per change.** When the example cell already has a hit tagged with this branch and merge-base, an earlier review-pass found it on this same change (before a fix-first round, say). Replace that example and leave the count and `since promoted` alone: it's the same mistake found again, not a second one.
   - **Held.** When the finding came from the row's own enforcer (stage 0 failed its `test:` or `lint:`, or its `qlint:` rule FAILed), the enforcer did its job. Tag the example `[held]`, raise the count, leave `since promoted` alone, and propose nothing for it.
   - **Escaped**: the count goes up by 2 (Escaped defects, below).

   On a promoted row, any other hit also raises `since promoted`.
4. **Propose**, per the ladder and escalation rules below.
5. **Upstream**: look for each class recorded this run in the other ledgers in `~/.claude/review-ledger/`. A class another repo's ledger also has is proposed upstream as a rule in the skill that owns that area (a language idiom to `code-craft`, a review blind spot to `implementation-review`): name the target file and draft the line. Don't edit the skill in this run.
6. **Record validations**: for each qualitative lint stage 0 validated and found sound, write its line in the validation record ([qualitative-lints.md](qualitative-lints.md)). The record sits next to the ledger, outside the repo, so this needs no ask.
7. **Print** one line: `ledger: recorded N, proposed P, promoted K, escaped E, held H, upstream U`. Add any rows the repair couldn't read, any proposal still waiting on its follow-up item, and each validation recorded.

Steps 1, 2 and 6 run whenever there's something for them, even on a clean verdict; steps 3 to 5 only when there's something to record. Reread the ledger right before writing it.

## The ladder

A hit that leaves a `watching` row at count 2 or more gets one proposal: a hit on another change than the earlier one, an escaped first hit, or the next hit on an old row migrated at a higher count. Try the levels strongest first and propose the first one that works:

1. **design**: make the mistake impossible to write. One module owns the write, a type can't be built wrong, the unsafe call isn't exported.
2. **check**: a test, a deterministic lint rule or a type check that fails on the mistake.
3. **qlint**: a qualitative lint, for a rule a judgment can state but no parser can ([qualitative-lints.md](qualitative-lints.md)).
4. **prose**: a CLAUDE.md line, only when nothing above can catch it, for example a process rule about how a fixture was produced.

The proposal names the class, the level, both hits (the example cell and this run), why each stronger level doesn't work, the planned `enforced by`, and the past commit the new check must fail on: the commit that introduced the earlier hit's mistake. Find it on the earlier hit's file with `git log --format=%h -S"$snippet" -- <file>`, where `$snippet` is a shell variable holding a short piece of the mistaken code (repo text can contain a quote). Take the oldest commit listed: it's the one that added the snippet, while the newest is often the fix that removed it. Before naming it, check that `git show <commit>:<file>` contains the mistake. When nothing turns up, try `git log -- <file>` around the earlier hit's date; when that fails too, write "commit not found" and leave it for the follow-up.

- **Your own repo** (step 1 of the protocol decides): show the proposal and offer to file it as `docs/intent/NNNN-<class>.md` (the next free NNNN). On a yes, write it, then set the row to `proposed:<level>` with the planned `enforced by`. If the write fails, the row keeps its status and the print line says why. A prose proposal skips the item: on a yes, write the line into CLAUDE.md and set the row to `promoted:prose`, enforced by `CLAUDE.md: "<the line's first words>"`, promoted on today, since promoted 0.
- **A client repo**: print the proposal in the verdict and write nothing into the repo, not even a CLAUDE.md line; the user carries it through the client's own review. The row still goes to `proposed:<level>`, since the ledger lives outside the repo, and flips when the enforcer reaches the client's default branch.
- **Declined**: the row keeps its status, and its next hit proposes again.
- **Pending**: a hit on a `proposed:<level>` row raises the count without a second item. In your own repo the print line names the waiting item. In a client repo, print the proposal again with the new hit: nothing in the repo shows whether the client ever took it.

## Escalation

A hit on a promoted row that got past its enforcer means the enforcer didn't hold:

- **`promoted:prose`**: propose a check (or a design change) right away. The line was there and the mistake happened anyway. Re-proposing or rewording the line is not escalation.
- **`promoted:check`, `promoted:qlint` or `promoted:design`**: name the enforcer that missed it and why it missed (a test that lists routes by hand doesn't see a new route), then propose widening it or moving one level up.
- Before escalating, confirm the enforcer still exists, looking where Flip looks. If it's gone, the row goes back to `proposed:<level>`, and the proposal says the enforcer was removed. A migrated prose row names only its file: find the line, and add its first words to `enforced by` when you do.

An escalation proposal is filed or printed like a ladder proposal. Once filed, the row reads `proposed:<new level>` with the new planned enforcer, and `promoted on` and `since promoted` keep their values until the flip resets them.

## Escaped defects

An escaped defect is a bug whose lines had already reached origin's default branch. Every check in the chain missed it, which is why it counts 2.

- **Input**: a caller passes `bug: <what was wrong>; should have caught it: <check>`. dev-flow's bug tier passes it for a defect found in shipped code; a user reviewing a fix by hand can too. When the `should have caught it` part is missing, record `should have caught it: not named` and say so in the print line.
- **Git decides.** Take the lines the fix deletes or changes, or the hunk's context lines when it only adds lines, and blame them as they stood just before the fix:
  - an uncommitted fix: the base side of `git diff HEAD`, blamed at `HEAD`;
  - a fix committed on the branch: find the fix commit in `git log <merge-base>..HEAD -- <file>` (the one whose diff is the fix), take the base side of `git show <fix>`, and blame at `<fix>^`. Blaming at the merge-base instead would skip an earlier branch commit that wrote the bug, and call it escaped.

  Blame with `git blame -L <a>,<b> <rev> -- <file>`. The bug escaped when a blamed commit is on origin's default branch: `git merge-base --is-ancestor <commit> origin/HEAD` (fall back to `origin/main` or `origin/master` when `origin/HEAD` isn't set). A line that doesn't exist at that revision (a file the fix creates) has no history to blame, so it doesn't count. With no origin, git can't tell: record an ordinary hit and say why.
- **Record**: an escaped bug raises the count by 2, and its example reads `[escaped] <file>: <what was wrong> (should have caught it: <check>)`. A bug in lines the same branch wrote earlier, whose blamed commits aren't on the default branch, is an ordinary hit: count up by 1, no tag.

## Migration

The old format has six columns ending in `status`; match the header case-insensitively (`Class`, `Count` turn up too). On the first write:

1. Copy the file to `<repo>.md.<YYYY-MM-DD>.bak`, never overwriting an existing backup (add `-2` when that name is taken).
2. Rewrite the header with nine columns and give every row the three new cells.
3. Convert each status:
   - `watching` stays `watching`, whatever its count. Its next hit proposes through the ladder.
   - `promoted` and `promoted (<note>)` become `promoted:prose`. `enforced by` is the prose file the note names (`CLAUDE.md` for "repo CLAUDE.md", or `AGENTS.md`, a skill reference such as `code-craft ts A19`, a doc path), defaulting to `CLAUDE.md`, with any ticket or PR reference kept in parentheses. The old ledger never kept the line's words, so leave them out; Escalation adds them later. `promoted on` is the note's date if it has one, else the migration day. `since promoted` is 0, because hits since promotion weren't tracked.
   - Anything else stays as written and is listed in the print line as unmigrated.
4. **Backfill**: each old promoted row at 5 or more hits gets one escalation proposal now, all in one bundled list with one ask. Five is at least three hits past the two that promoted it, so the line clearly didn't hold; under 5 the hits may all predate the line, so the row waits for its next hit like any other. This happens only during migration, so it never repeats.
