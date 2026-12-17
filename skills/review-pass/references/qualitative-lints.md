# Qualitative lints

review-pass owns this. Other skills name review-pass instead of restating it.

A qualitative lint is a rule a judgment can state but no parser can: "every request-body read goes through `read_capped`", "tests wait on a condition, never on a fixed sleep". Haiku judges it against the diff hunks the rule guards. On the ladder it sits below a deterministic check and above a CLAUDE.md line ([ledger.md](ledger.md)): the rule is applied to every matching change, not just read when someone remembers to.

## Where rules live

- **Your own repo**: `.claude/lints/<id>.md`, committed, so the rule travels with the code it guards.
- **A client repo**: `~/.claude/review-ledger/<repo>.lints/<id>.md`, next to the ledger, never in the client's tree. `<repo>` is named as for the ledger.

Both use the same format. Stage 0 reads both places for the repo under review.

## Format

```markdown
---
id: body-cap-on-every-reader
class: body-cap-on-one-route-only
paths: ["worker/src/**"]
validated-with: claude-haiku-5-5
---

# Every request-body read goes through read_capped

**Rule.** <what a change must or must not do, specific enough to judge one hunk>

**Why.** <the failure it prevents, one or two sentences>

## Examples

### pass
<fenced code that follows the rule>

### fail
<fenced code that breaks it>

### near-miss (pass)
<fenced code that looks like a violation and isn't>
```

- **id**: kebab, the same as the file name.
- **class**: the ledger class this rule enforces. A FAIL the user confirms counts as a hit on it.
- **paths**: repo-relative globs. The rule judges only diff hunks in files they match.
- **validated-with**: the model id the rule last judged all its own examples correctly with. Absent on a rule nobody has validated yet.
- **Examples**: at least one `pass`, one `fail` and one near-miss. A near-miss looks like the other verdict, and its heading carries the verdict it should get: `near-miss (pass)` or `near-miss (fail)`. Without one, a rule that flags every `.text()` call would pass its own examples and still be wrong.

A rule is **broken** when its frontmatter lacks `id`, `class` or `paths`, when it has no near-miss example (or no pass or no fail one), or when the judge gets any of its own examples wrong. A broken rule is reported with the reason and doesn't run on the diff.

## Running

Stage 0 runs the qualitative lints after the deterministic commands, at every depth and on docs-only diffs too: a rule's `paths` decide, not the diff's type.

1. **Match.** List the changed files of the review target (`git diff --name-only <merge-base>` plus `git ls-files --others --exclude-standard`) and match each rule's `paths` against them. A rule with no match gets the line `not run: no changes under <paths>`.
2. **Validate** a matching rule first when the diff adds or edits its file, when it has no `validated-with`, or when its `validated-with` differs from the model id the judge reports (below).
3. **Judge.** One Agent subagent per matching rule, with `model: "haiku"`, all launched in parallel. The brief carries the rule file verbatim and only the matching hunks (`git diff <merge-base> -- <matched files>`; an untracked file goes in whole, as added lines). Nothing from this session: no summary of the change, no hint of what to expect. The reply opens with the exact model id the subagent runs as, then one line per finding: `PASS`, or `FAIL <file>:<line>: <why>`, with the line number from the new side of the hunk.

## Validating a rule

One Haiku subagent gets the rule's **Rule** and **Why**, and its examples numbered and stripped of their headings, so it can't copy the expected verdicts. It judges each one PASS or FAIL and opens its reply with its model id. Compare with the headings:

- **All correct**: the rule is sound. When the reported model id differs from `validated-with` (or there was none), step 7 writes the new id ([ledger.md](ledger.md)). Then judge the diff.
- **Any wrong**: the rule is broken. Report which example came out wrong and how (`broken: near-miss example 3 judged FAIL, expected PASS`), and don't run it on the diff.

## In the verdict

- **FAIL** goes in as needing the user: rule id, file, line, why. It never blocks on its own, so it doesn't make the verdict fix-first; while it waits on the user, the go/no-go is needs-a-human, never ship. The user confirms or dismisses it, and a confirmed FAIL is a step 7 hit on the rule's `class`.
- **PASS** gets one line per rule.
- **Broken** rules are listed with the reason. The class they guard went unchecked, so like any check that couldn't run they cap the go/no-go at needs-a-human.
- **A rule file the diff adds or edits** is one of stage 0's own inputs, so it's quoted and flagged needs-a-human too ([stage-0.md](stage-0.md)).

## Cost

One Haiku call per matching rule per run, plus one validation call when a rule is new, changed or due after a model change. Rules whose `paths` miss the diff cost nothing.
