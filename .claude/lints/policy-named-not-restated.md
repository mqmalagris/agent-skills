---
id: policy-named-not-restated
class: policy-restated-outside-owner
paths: ["skills/*/*.md", "skills/*/references/**/*.md", "skills/*/reference/**/*.md", "skills/*/resources/**/*.md", "skills/*/frameworks/**/*.md", "skills/*/topics/**/*.md", "skills/*/languages/**/*.md", "skills/*/workflows/**/*.md", "skills/*/checklists/**/*.md", "skills/*/general/**/*.md", "CLAUDE.md", "VERSIONING.md"]
model: sonnet
---

# A rule's owner is named, not restated

**Rule.** Judge only added lines, each read with its hunk's context lines and the file it's in. Removed lines are never judged, and a name in a removed line doesn't count as naming an owner.

When an added line, or a context line next to it, names another file, script, section or table as the place a rule lives (`eval-run.sh`, "the ladder", "the Check kinds table", "per stage-0.md"), the added text may point at it and say in a clause what it gates (the eval run, the publish, the push), then stop. It FAILs when it goes on to state that owner's rule itself: when it applies, which cases trigger it, what it accepts or rejects, its steps, or the list of things it covers, in any wording. Saying which cases the owner's check covers ("every new or changed case", "linters and formatters") states its rule; naming the thing it gates doesn't. The owner can be another section or table of the same file: a section that names it and then restates it FAILs as a copy in another file would.

These PASS:
- the owning place itself, adding to or rewording the rule where it lives (rows added to the table it names, under that table's own heading), at any length;
- an added line stating a new step or requirement this file owns, naming the other file only as where something comes from. If that line also states the owner's condition, it FAILs;
- a restatement when no added or context line in the hunk names an owner: who owns a rule can't be judged from a hunk that doesn't say.

**Why.** Every copy of a rule is one more place that drifts: in this repo each restated copy dropped part of the original (the origin fallbacks, the files a linter is told to skip, the tag requirement's case). The owner already says it; naming the owner is enough, and only the user can decide a copy is worth keeping. Removing a copy that already exists goes through rewrite-keeps-instructions like any other removed instruction.

## Examples

### fail
```diff
@@ -21 +21 @@ skills/publish-skill/SKILL.md
-   It refreshes a repo cache, copies the skill, mints `plugin.json`, upserts `marketplace.json`, validates all JSON, commits on a `publish/<name>-v<version>` branch, and opens a PR against `main`. If the skill ships an `evals/` suite, the script runs it on your own Claude login before committing and commits the result to `evals-history/<name>.jsonl`; a suite below threshold aborts the publish.
+   It refreshes a repo cache, copies the skill, mints `plugin.json`, upserts `marketplace.json`, validates all JSON, commits on a `publish/<name>-v<version>` branch, and opens a PR against `main`. If the skill ships an `evals/` suite, the script runs it on your own Claude login before committing (`scripts/eval-run.sh <name> --record --base origin/main`) and commits the result to `evals-history/<name>.jsonl`; a suite below threshold aborts the publish, and so does a new or changed case that passes on the published text without the `passes-on-base` tag.
```

### fail
```diff
@@ -60,2 +60,4 @@ skills/review-pass/references/stage-0.md
 ## Changes to stage 0's own inputs
-A diff that edits a check's config is one of stage 0's own inputs.
+A diff that edits any input the Check kinds table lists for a kind is one of stage 0's own inputs: a linter's config and the files it's told to skip,
+a formatter's config, a typechecker's `include` and `exclude`, the test runner's config, and an audit's ignore list and severity threshold.
 Quote it and flag it needs-a-human.
```

### fail
```diff
@@ -54,1 +54,2 @@ skills/review-pass/references/ledger.md
 - **A pre-existing finding.** A confirmed blocker or should-fix in code the reviewed diff never touched shipped too.
+  Find the change that brought it as the ladder does: run `git log -S` for the mistaken lines on `origin/HEAD`, take the oldest commit it lists, and when it lists none, take the commit `git blame` gives for the nearest lines.
```

### pass
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+Its eval run is gated by eval-run.sh's base check (see eval-run.sh).
```

### pass
```diff
@@ -40,2 +40,4 @@ skills/review-pass/references/stage-0.md
 ## Check kinds
+| lint | a linter's run | its config, and the files it's told to skip |
+| audit | a dependency audit | its ignore list and severity threshold (`audit-level` in `.npmrc`) |
 Each kind's inputs are stage 0's own inputs.
```

### near-miss (pass)
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+It then commits the record eval-run.sh writes to `evals-history/<name>.jsonl` on the publish branch, in the same commit as the skill.
```

### near-miss (fail)
```diff
@@ -21,2 +21,3 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
 Its base check belongs to eval-run.sh.
+A case that passes on the base without the `passes-on-base` tag aborts the run.
```

### near-miss (fail)
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+eval-run.sh's base check gates every new or changed case.
```

### near-miss (pass)
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+eval-run.sh's base check gates the eval run.
```

### near-miss (pass)
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+A case that passes on the base without the `passes-on-base` tag aborts the run.
```

### near-miss (pass)
```diff
@@ -21,2 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
-A suite below threshold aborts, and so does a case that passes on the published text without the `passes-on-base` tag (see eval-run.sh).
+eval-run.sh's base check gates the eval run.
```

### near-miss (pass)
```diff
@@ -21,2 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
-Its base check belongs to eval-run.sh.
+A case that passes on the base without the `passes-on-base` tag aborts the run.
```

### near-miss (fail)
```diff
@@ -21,1 +21,2 @@ skills/publish-skill/SKILL.md
 If the skill ships an `evals/` suite, the script runs it before committing.
+It then commits the record eval-run.sh writes, but only when every new or changed case without the `passes-on-base` tag failed on the base.
```
