# The review ledger

review-pass owns the ledger and everything below. Other skills name review-pass instead of restating it.

The ledger is the repo's rule table. Each row is one mistake class: how often it has happened, and what, if anything, now stops it from happening again. A rule counts as enforced only when something in the repo enforces it. A CLAUDE.md line is the weakest such thing, and a hit on a class that "has a rule" is the signal that the rule isn't holding.

## Where it lives

`~/.claude/review-ledger/<repo>.md`. `<repo>` names the main checkout, so a run inside a worktree finds the same file. Take `git rev-parse --path-format=absolute --git-common-dir`: when its last folder is `.git`, `<repo>` is the folder above it; otherwise (a submodule's `.git/modules/<name>`, a bare repo's `<name>.git`) it's that last folder's own name, without a `.git` suffix. Don't use `--show-toplevel`: inside a dev-flow worktree it returns the worktree's slug, and the run would start a second ledger nobody reads.

When the file doesn't exist, create it with the header below. It lives outside the repo on purpose: a log of a client codebase's recurring mistakes is not something to commit into their history. A client repo's qualitative lint rules, and the record of which rules were validated, live next to it ([qualitative-lints.md](qualitative-lints.md)), and so can follow-up items (Where follow-up items go, below).

## Format

```
# Review ledger: <repo>

| class | count | first seen | last seen | example | status | enforced by | promoted on | since promoted |
|---|---|---|---|---|---|---|---|---|
```

- **class**: a short kebab slug naming the pattern (`check-then-act-outside-transaction`), never a file or line. Reuse an existing class when it's the same mistake in a new place: a ledger full of near-duplicate classes never reaches a count of two.
- **count**: hits, as Record (below) counts them.
- **example**: the hits, newest last, each as `<file>: <what went wrong> (<branch>@<merge-base short sha>)`, separated by `; `. Keep the newest three: three show the pattern, and more make the row unreadable. Write a `|` inside any cell as `\|`, or it splits the row. A cell written before 0.7.0 can run newest first, hold more than three hits, and tag them the old way (Old-format tags, under Record). Leave it as written until the row's next hit, then rewrite it to the newest three, newest last, ordering the old hits by their dates (an undated one first); the dated backup keeps the full text.
- **status**: `watching`, `proposed:<level>` or `promoted:<level>`, where the level is one of the ladder's: `design`, `check`, `qlint` or `prose`.
- **enforced by**: empty while watching. Otherwise the enforcer, planned (`proposed`) or found (`promoted`):

  | Level | enforced by |
  |---|---|
  | design | `design:<module>`: the one place the write or call can happen |
  | check | `test:<name>`, `lint:<rule-id>` (a deterministic lint rule), `type:<name>` |
  | qlint | `qlint:<id>`: a qualitative lint rule file |
  | prose | `<file>: "<the line's first words>"`, for example `CLAUDE.md: "Every query on tenant data"`, or a skill reference such as `code-craft ts A19` |

  An escalated row (Escalation, below) names its planned enforcer and then the one it replaces: `<new planned enforcer>, replacing <old enforced by>`, or `<new planned enforcer>, replacing (removed)` when the old one was already gone.

- **promoted on**: the date the row became `promoted:<level>`.
- **since promoted**: hits since that date that got past the enforcer. Anything above 0 means it isn't holding.

## Step 7, in order

1. **Repair**: migrate an old-format ledger (below), and pad any row shorter than the header with empty cells; an older install can leave one.
2. **Flip** each `proposed:<level>` row whose enforcer has reached origin's default branch to `promoted:<level>`, with today as `promoted on` and `since promoted` 0, and drop any `, replacing <old enforced by>` part an escalation left. Look for the `enforced by` reference (the planned one, before any `replacing`) there, not in the working tree: `git grep -n -F -e "<reference>" origin/HEAD` (fall back to `origin/main` or `origin/master` when `origin/HEAD` isn't set, and to the merge-base when there's no origin). The reference is the lint rule id in the lint config or a local rule file, the test or type name in the source, the qualitative lint file, the prose line's words, or for `design:` the module, with the old way of doing it gone. An enforcer that exists only in the diff under review hasn't merged, and the change under review can't vouch for itself. Not found means the row stays `proposed`.
3. **Record** the hits: each confirmed blocker or should-fix (not nits, not bot findings you rejected), each qualitative lint FAIL the user confirmed (on the rule file's `class`), and the bug a caller passed in with `bug:` (Escaped defects, below). For each, raise the count by 1, set last seen and add the example, except:
   - **Once per run.** The same class hit several times in one run counts once, by the most any one of those hits would add on its own under the rules below: 2 for a new escaped hit (a pre-existing finding next to a hit in the diff, say), 1 for an ordinary hit or an upgrade, 0 for one already logged.
   - **Once per change.** When the example cell already has a hit tagged with this branch and merge-base, an earlier review-pass found it on this same change (before a fix-first round, say). Replace that example and leave the count and `since promoted` alone: it's the same mistake found again, not a second one.
   - **Old-format tags.** A hit logged before 0.7.0 is tagged with a date and a change name (`03-04 (csv export): <file>: ...`) instead of a branch and merge-base. It counts as this change's, for Once per change and for A shipped mistake already in the ledger, when it names a file the change touched and its date, read in the window's year, falls between the merge-base's date and the merge's (`git log -1 --format=%cs <commit>`; today, for a branch not merged yet). The window starts at the merge-base, not the branch's first commit, because a review of uncommitted work could run before that commit existed. Say `matched by date` in the print line. When another change to that file landed on the default branch in that window, the hit can't be pinned to this change: count the new hit, and say so in the print line. `git log --first-parent --format=%h <merge-base>..<merge> -- <file>` (`<merge-base>..origin/HEAD` for a branch not merged yet) lists what landed; any commit in it other than this change's own merge is another change. An old hit with no date never matches. Never rewrite an old tag.
   - **Review of merged code.** Only a commit-range target can be merged code: the working tree and `--staged` hold changes nobody has committed yet, whatever branch they sit on. When the range's end is already on origin's default branch (`git merge-base --is-ancestor <end> origin/HEAD`, falling back to `origin/main` or `origin/master` when `origin/HEAD` isn't set; with no origin git can't tell, so record ordinary hits and say why), every confirmed finding in it shipped: record it as escaped (+2, below), with `should have caught it:` naming the review that ran before the merge (`review-pass before the merge`, say). The change is the merged branch, and its hits carry its tag:
     - **The merge** is the range's end when `git rev-list --first-parent origin/HEAD` lists the end, and otherwise the first commit on that line that contains it (`git rev-list --first-parent --ancestry-path --reverse <end>..origin/HEAD`, the first listed).
     - **A merge commit** (two parents) names the branch in its message, and the merge-base is `git merge-base <merge>^1 <merge>^2`. Tag the hits `<branch>@<merge-base>`.
     - **A squash or rebase merge** (one parent) leaves no merge-base to recompute. Take the branch from its pull request (`gh pr list --state merged --search <merge> --json number,headRefName`) and match the row's hits on that branch name alone; tag new hits `<branch>@<short sha of <merge>^1>`. When no pull request turns up (a direct push, or `gh` can't reach GitHub), tag them `<default branch>@<short sha of <merge>^1>`, and say in the print line that a hit the review before the merge logged couldn't be matched.

     When the row already holds a hit for that change, A shipped mistake already in the ledger applies instead.
   - **A pre-existing finding.** A confirmed blocker or should-fix in code the reviewed diff never touched, which was already wrong on origin's default branch before this change, shipped too. It has to be wrong without this change: an omission the change made (a path it should also have guarded, a doc its new behavior made stale) is this change's own hit, recorded like the change's other hits (1, or escaped when the change has merged, under Review of merged code), and when the ladder gets to its lines, it quotes them from the file at the range's end (its item 3). Record a pre-existing finding as escaped (+2), with `should have caught it:` naming the review of the change that brought it, and say `pre-existing` in the print line. With no origin, git can't tell what shipped: record an ordinary hit and say why.

     That change is the one whose merge brought the mistaken lines. Find the commit that introduced them (Finding the introducing commit, below), searching origin's default branch (`origin/HEAD`, falling back to `origin/main` or `origin/master`). Then take the first commit on the default branch's first-parent line that contains it, as Review of merged code finds the merge, and tag the hit as that rule tags a merge. A direct push is a one-parent commit no pull request names, so it's tagged with its parent; a root commit has no parent, so tag it `<default branch>@<its own short sha>`. When the section finds no commit, record the finding as escaped anyway, tagged `<default branch>@<short sha of the branch searched>`, with `should have caught it: not found`, and say so in the print line.
   - **A shipped mistake already in the ledger.** A hit has shipped when git decides a `bug:` escaped (Escaped defects, below), the review is of merged code (above), or it's a pre-existing finding (above). When the row already holds a hit for that same mistake, update that hit instead of adding one. For merged code, that's a hit in the same file tagged with the merged change or matched to it by date, and for a pre-existing finding the same with the change that introduced it (a rerun of this review finds its own earlier hit there, already `[escaped]`); either way, its example has to describe the same lines; for a `bug:`, a hit in the same file whose example describes the lines the fix changes. Another hit of the class in the same file is a different mistake. Then:
     - a plain hit (counted 1) is upgraded: tag its example `[escaped]`, add its `should have caught it`, keep its change tag as written (an old-format tag too), and raise the count by 1, so that hit now counts 2;
     - a hit already tagged `[escaped]` adds nothing.

     Either way, add no second example, and leave `since promoted` alone: it counts hits that got past the enforcer after the promotion, and an upgrade is no new hit. A shipped mistake that matches no hit is a new escaped example (+2), and a `bug:` git calls branch-local follows the rules above like any other hit.
   - **Held.** When the finding came from the row's own enforcer (stage 0 failed its `test:` or `lint:`, or its `qlint:` rule FAILed), the enforcer did its job. On an escalated row, the old enforcer named after `replacing` is the row's own too. Tag the example `[held]`, raise the count, leave `since promoted` alone, and propose nothing for it.
   - **Escaped**: the count goes up by 2 (Escaped defects, below).

   On a promoted row, any other hit also raises `since promoted`. So does a hit on an escalated row (`proposed:<level>` that still carries `promoted on`) while its old enforcer, the one named after `replacing` in `enforced by` (Escalation, below), is still found where Flip looks: the hit got past it. When the old enforcer is gone (`replacing (removed)`, or no longer found), only the count rises. An escalated row with no `replacing` part was escalated before review-pass 0.9.1, which didn't keep the old enforcer: count it as still in place.
4. **Propose**, per the ladder and escalation rules below.
5. **Upstream**: look for each class recorded this run in the other ledgers, the `<repo>.md` files in `~/.claude/review-ledger/` other than this repo's own (not the backups, nor the folders next to them), by meaning, not by name. Read each row's class and examples: a row is a match when it describes the same mistake, whatever it's called (`missing-tenant-filter` and `query-without-workspace-scope`). A mistake another repo's ledger also has is proposed upstream as a rule in the skill that owns that area (a language idiom to `code-craft`, a review blind spot to `implementation-review`): name the target file and draft the line in general terms, with no file, name or code from either repo, since the skill is shared and a client's code stays with the client. Don't edit the skill in this run.
   - **Rename.** For a match under two names, offer to rename one of the rows so the pair shares a name, one yes or no per pair, so the next run matches by name. A row with an enforcer, planned or found, keeps its name, since its enforcer and any item filed for it are written against that name, and the other row takes it; when neither row has one, the user picks the name. Make the offer even when the kept name reads narrower than the other row's hits: say so with the offer, and let the user decide. Offer no rename when:
     - both rows have an enforcer;
     - a qualitative lint names either class: `qlint:<id>` in either row's `enforced by`, or a rule file whose `class:` is that name, in this repo's `.claude/lints/` or next to either ledger ([qualitative-lints.md](qualitative-lints.md) says where rules live). Renaming would leave the rule's FAILs counting on a row that no longer exists. The other repo's own `.claude/lints/` can't be read from here, so say that with the offer;
     - the ledger being renamed already has a row under the shared name: say the two rows there need merging by hand.

     On a yes, rename that one row's class and nothing else; if its file can't be written, rename nothing and say why. Report the match either way.
6. **Record validations**: for each qualitative lint stage 0 validated and found sound, write its line in the validation record, its `passes` cell naming the passes that ran ([qualitative-lints.md](qualitative-lints.md); which copy gets a line is [stage-0.md](stage-0.md#changes-to-stage-0s-own-inputs)'s call). The record sits next to the ledger, outside the repo, so this needs no ask.
7. **Print** one line: `ledger: recorded N, proposed P, promoted K, escaped E, held H, upstream U`, where an upgraded hit and a pre-existing finding count in `escaped`. Add each pre-existing finding recorded, any rows the repair couldn't read, any old hit `matched by date` or that couldn't be pinned to one change, any hit a merged-code review couldn't match, each rename done or refused, any proposal still waiting on its follow-up item, and each validation recorded.

Steps 1, 2 and 6 run whenever there's something for them, even on a clean verdict; steps 3 to 5 only when there's something to record. Reread the ledger right before writing it.

## The ladder

A hit that leaves a `watching` row at count 2 or more gets one proposal: a hit on another change than the earlier one, an escaped first hit, or the next hit on an old row migrated at a higher count. Try the levels strongest first and propose the first one that works:

1. **design**: make the mistake impossible to write. One module owns the write, a type can't be built wrong, the unsafe call isn't exported.
2. **check**: a test, a deterministic lint rule or a type check that fails on the mistake.
3. **qlint**: a qualitative lint, for a rule a judgment can state but no parser can ([qualitative-lints.md](qualitative-lints.md)).
4. **prose**: a CLAUDE.md line, only when nothing above can catch it, for example a process rule about how a fixture was produced.

The proposal names the class, the level, both hits (the example cell and this run), why each stronger level doesn't work, the planned `enforced by`, and a failing example: something the new check must fail on. Take the first of these that exists, except that when the proposal targets this run's instance (it names the one module, path or call site this run's hit is in), this run's hit goes first: its commit when it's committed on the change, else its lines (item 3).

1. **The commit that introduced the oldest hit's mistake**, in that hit's file, searching from `HEAD` (Finding the introducing commit, below).
2. **The same for each newer hit in the example cell**, then for this run's hit when it's committed on the change, searching `<merge-base>..<end>`, where `<end>` is the range's end for a commit-range review and `HEAD` otherwise. When the walk reaches the merge-base with the mistake still there, it isn't this change's commit: go on to item 3.
3. **The mistaken lines themselves**, quoted from this run's diff with their file, when no commit holds the mistake. When the mistake is an omission in lines the change left alone (a path the change should also have guarded), quote those lines from the file at the range's end, the working tree for an uncommitted change. A mistake fixed before it was committed leaves no commit behind, which is common: the lines are then what the check is written against. Quote the mistaken lines, not the whole hunk.

A hit's tag (`<branch>@<sha>`) names the merge-base its change started from, not a commit that holds the mistake: never offer that sha as the failing example, or call it the hit's commit. Name the commit with its mistaken lines quoted as they stand at it, from the section's `git show`: that's what the new check must fail on. When the section finds no commit for a hit, the chain moves on. "Commit not found" never stands alone: when no commit holds the mistake, the quoted lines are the failing example.

- **Your own repo** (step 1 of the protocol decides): show the proposal and offer to file it as a follow-up item (Where follow-up items go, below). On a yes, write it, then set the row to `proposed:<level>` with the planned `enforced by`. If the write fails, the row keeps its status and the print line says why. A prose proposal skips the item: on a yes, write the line into CLAUDE.md and set the row to `promoted:prose`, enforced by `CLAUDE.md: "<the line's first words>"`, promoted on today, since promoted 0.
- **A client repo**: print the proposal in the verdict and write nothing into the repo, not even a CLAUDE.md line; the user carries it through the client's own review. The row still goes to `proposed:<level>`, since the ledger lives outside the repo, and flips when the enforcer reaches the client's default branch.
- **Declined**: the row keeps its status, and its next hit proposes again.
- **Pending**: a hit on a `proposed:<level>` row raises the count without a second item. In your own repo the print line names the waiting item. In a client repo, print the proposal again with the new hit: nothing in the repo shows whether the client ever took it.

## Escalation

A hit on a promoted row that got past its enforcer means the enforcer didn't hold:

- **`promoted:prose`**: propose a stronger enforcer right away. The line was there and the mistake happened anyway. Try a design change and a check first. When neither can state the rule, because it takes judging meaning (whether an error message tells the user what to do next, say), propose a qlint, and say in the proposal why a check and a design can't state it. A rule a parser can see (a route registered without the auth middleware) is a check, not a qlint. Decide that on the narrowest rule that would have caught this hit, not on a wider one you could write about the same class: when a parser can see the narrow form (which calls, assertions or imports the changed code holds), propose the check, even if the wider rule would take judgment. When what the code must hold is stated case by case in free text the change writes (a plan row, doc or comment saying what a test covers), and tying that text to the code takes reading what its words mean, the rule takes judgment even if the code half is parser-visible: a parser can list a test's arguments, but not tell which of them the row's words mean. A requirement stated once (the promoted line itself), or in a field a script can read (a plan column of test names to match against the test titles), still makes a check. Re-proposing or rewording the line is not escalation. When not even a qlint can state it (a process rule, like the ladder's prose example), propose nothing: the row stays as it is, and the print line says why.
- **`promoted:check`, `promoted:qlint` or `promoted:design`**: name the enforcer that missed it and why it missed (a test that lists routes by hand doesn't see a new route), then propose widening it or moving one level up.
- Before escalating, confirm the enforcer still exists, looking where Flip looks. If it's gone, the row goes back to `proposed:<level>`, the proposal says the enforcer was removed, and `enforced by` reads `<planned enforcer>, replacing (removed)`, so a later hit raises only the count (Record, above). A migrated prose row names only its file: find the line, and add its first words to `enforced by` when you do.

An escalation proposal has the same parts as a ladder proposal, its failing example included, and is filed or printed the same way. Once filed, or printed in a client repo, the row reads `proposed:<new level>`, and `enforced by` keeps the old enforcer after the new one: `<new planned enforcer>, replacing <old enforced by>`, so a later hit can tell whether the old one still stands (Record, above). When the new enforcer widens the old one (the same test or rule, made to see more), name it by what's new (a new test name, a rule option): Flip looks for the planned reference, and the old one's name is already on the default branch. `promoted on` and `since promoted` keep their values until the flip, which drops the `replacing` part and resets them.

## Where follow-up items go

In the user's own repo, a follow-up item (a ladder or escalation proposal, or stage 0's add-lint item) is filed as `NNNN-<name>.md`, where `<name>` is the class, or `add-lint`:
- **From the main checkout** (`git rev-parse --path-format=absolute --git-dir` and `--path-format=absolute --git-common-dir` print the same folder), in its `docs/intent/` folder when it has one. When it doesn't, the item goes next to the ledger, as `~/.claude/review-ledger/<repo>.intent/NNNN-<name>.md`, so nothing new appears in the repo: a folder the repo never had would start a convention nobody chose.
- **From a linked worktree** (the two folders differ, as in a dev-flow run; compare the absolute forms, since the plain ones differ in a main checkout's subfolder too), always next to the ledger, in `<repo>.intent/`. The worktree is removed after the merge and takes its files with it, and a worktree session may not be able to write to the main checkout.

NNNN is the next free number over every place items live: `<repo>.intent/`, the current checkout's own `docs/intent/` (a worktree's branch can add items), the main checkout's `docs/intent/` (the folder above `--git-common-dir`, as Where it lives finds it, untracked items included) and the `docs/intent/` on origin's default branch. Say where the item went. Before filing or citing an item (stage 0's existing `*-add-lint.md`, a Pending row's waiting item), look in all of them: a repo can hold items in each, from before and after its `docs/intent/` existed, or from runs in a worktree. A client repo gets no item: its proposals are printed (The ladder, above).

## Finding the introducing commit

This is the one place that says how to find the commit that wrote a mistake. A step that needs one names this section and gives:

- the file;
- what to search, `<rev>`: a branch (`HEAD`, `origin/HEAD`) or a range `<merge-base>..<end>`. `<rev>`'s end is the branch itself, or `<end>`;
- the mistaken lines, or for an omission, the nearest lines;
- the hit's date, when there is one.

1. **A candidate.**
   - **The lines still exist at `<rev>`'s end:** find them there by their content (`git show <rev's end>:<file>`), since a finding's line numbers can come from another version of the file. Take the commit `git blame -w -L <a>,<b> <rev's end> -- <file>` names for them. Blame reads the lines as they are now, so a mistake fixed and later written again starts in its latest run.
   - **They're gone** (the mistake was fixed since, the usual case for an old ledger hit): put a short piece of the mistaken code in a shell variable, `$snippet` (repo text can contain a quote), and run `git log --format=%h -S"$snippet" <rev> -- <file>`. Take the newest commit listed whose `git show <commit>:<file>` still holds the mistake: the newest listed is often the fix, which doesn't. When none does, go through the commits `git log --format=%h <rev> -- <file>` lists around the hit's date the same way, newest first.
2. **Walk back along the lines' own history.** A candidate can be a commit that only rewrote the lines (a reformat, a rename, a query moved into a constant). From it, `git log -L <a>,<b>:<file> --format=%h --no-patch <candidate>`, with the lines' numbers at the candidate, lists newest first only the commits that changed those lines, follows them across a rename, and leaves out commits on other branches that never touched them (a plain `git log -- <file>` lists those, and one would end the walk early). Go down that list while the file at each commit still holds the mistake, judged by what the code does, not by matching its text. The oldest that still holds it wrote it. Since the walk stops at the first commit without the mistake, a mistake fixed and later written again names the start of its latest run. For a range, stop at `<merge-base>`: a commit at or before it isn't on the change.
3. **Check the one you name.** Before naming a commit, show its file with `git show <its sha>:<path>`, where `<path>` is the file's name at that commit (after a rename, `git log --follow --name-only --format=%h <rev> -- <file>` prints the old one), and confirm the mistake is there. Never name a commit that fails this. A commit `git show` can't find (on a branch since deleted, say) is skipped. When no commit is left, the caller's fallback applies.

## Escaped defects

An escaped defect is a bug whose lines had already reached origin's default branch. Every check in the chain missed it, which is why it counts 2.

- **Input**: a caller passes `bug: <what was wrong>; should have caught it: <check>`. dev-flow's bug tier passes it for a defect found in shipped code; a user reviewing a fix by hand can too. When the `should have caught it` part is missing, record `should have caught it: not named` and say so in the print line.
- **Git decides.** Take the lines the fix deletes or changes, or the hunk's context lines when it only adds lines, and blame them as they stood just before the fix:
  - an uncommitted fix: the base side of `git diff HEAD`, blamed at `HEAD`;
  - a fix committed on the branch: find the fix commit in `git log <merge-base>..HEAD -- <file>` (the one whose diff is the fix), take the base side of `git show <fix>`, and blame at `<fix>^`. Blaming at the merge-base instead would skip an earlier branch commit that wrote the bug, and call it escaped.

  Blame with `git blame -L <a>,<b> <rev> -- <file>`. The bug escaped when a blamed commit is on origin's default branch: `git merge-base --is-ancestor <commit> origin/HEAD` (fall back to `origin/main` or `origin/master` when `origin/HEAD` isn't set). A line that doesn't exist at that revision (a file the fix creates) has no history to blame, so it doesn't count. With no origin, git can't tell: record an ordinary hit and say why.
- **Record**: an escaped bug raises the count by 2, and its example reads `[escaped] <file>: <what was wrong> (should have caught it: <check>) (<branch>@<merge-base short sha>)`, tagged like any hit (for merged code, with the merged change), so a later review of the same change can see it was counted. When the row already holds this bug, Record's rule for a shipped mistake already in the ledger applies instead, so one shipped bug never counts twice. A bug in lines the same branch wrote earlier, whose blamed commits aren't on the default branch, is an ordinary hit: count up by 1, no tag.
- **Merged code** reviewed later is escaped too, with no `bug:` needed: Record's rule for a review of merged code.
- **A pre-existing finding**, confirmed in code the reviewed diff never touched, is escaped too: Record's rule for it.

## Migration

The old format has six columns ending in `status`; match the header case-insensitively (`Class`, `Count` turn up too). On the first write:

1. Copy the file to `<repo>.md.<YYYY-MM-DD>.bak`, never overwriting an existing backup (add `-2` when that name is taken).
2. Rewrite the header with nine columns and give every row the three new cells. Leave each example cell as written, order and length included: the row's next hit tidies it (Format, above), and a row that never gets another hit never needs it.
3. Convert each status:
   - `watching` stays `watching`, whatever its count. Its next hit proposes through the ladder.
   - `promoted` and `promoted (<note>)` become `promoted:prose`. `enforced by` is the prose file the note names (`CLAUDE.md` for "repo CLAUDE.md", or `AGENTS.md`, a skill reference such as `code-craft ts A19`, a doc path), defaulting to `CLAUDE.md`, with any ticket or PR reference kept in parentheses. The old ledger never kept the line's words, so leave them out; Escalation adds them later. `promoted on` is the note's date if it has one, else the migration day. `since promoted` is 0, because hits since promotion weren't tracked.
   - Anything else stays as written and is listed in the print line as unmigrated.
4. **Backfill**: each old promoted row at 5 or more hits gets one escalation proposal now, all in one bundled list with one ask. Five is at least three hits past the two that promoted it, so the line clearly didn't hold; under 5 the hits may all predate the line, so the row waits for its next hit like any other. This happens only during migration, so it never repeats.
