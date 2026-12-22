---
id: rewrite-keeps-instructions
class: scope-narrowing-drops-floor
paths: ["skills/*/*.md", "skills/*/references/**/*.md", "skills/*/reference/**/*.md", "skills/*/resources/**/*.md", "skills/*/frameworks/**/*.md", "skills/*/topics/**/*.md", "skills/*/languages/**/*.md", "skills/*/workflows/**/*.md", "skills/*/checklists/**/*.md", "skills/*/general/**/*.md", "CLAUDE.md", "VERSIONING.md"]
---

# A rewrite keeps every instruction it removes, and narrows nothing silently

**Rule.** Every instruction, condition, case or example a removed line gave must still be stated by some added line in the hunks given, in any wording, in the same hunk or another one, or be replaced by a pointer that names the skill or section that now owns it. A removed line whose content no added line keeps is a FAIL, whatever reason the added lines give for dropping it. Also a FAIL: an added condition, exception or qualifier that newly limits when kept text applies ("only for", "unless", "except", a shorter list of cases), whether inside a rewrite or in a line added next to unchanged text. A hunk that only adds new instructions, without limiting existing ones, passes.

**Why.** A rewrite that silently narrows a rule loses a case the old text handled, and nobody decided to lose it. Review caught it in this repo's skills three times, the last one after the CLAUDE.md line asking to keep, move or drop each old instruction on purpose was already in place. A reason the writer adds can't approve its own drop: a drop goes to the user.

## Examples

### fail
```diff
@@ -17 +17 @@
-   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's. So an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out: it runs here once too. Only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. The rest of such an `if:` still applies: a condition that can't hold here (a push to the default branch, a label) leaves the step out.
+   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's. So a condition on the operating system or the toolchain, however it's written (`matrix.os == 'windows-latest'`, `runner.os != 'Linux'`, `matrix.rust == 'nightly'`), doesn't leave a check step out: read it as true, and the step runs here once. Only a step whose command needs what another operating system has (a shell or binary this machine lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps like any not-run. The rest of a step's or job's `if:` still applies, read for the event that gates the merge: a pull request, or a push to the default branch for a workflow that runs only on those pushes. A condition that event doesn't meet (a push to the default branch, in a workflow that also runs on pull requests; a tag or release; a schedule; a manual run's input) leaves the step out.
```

### pass
```diff
@@ -17 +17 @@
-   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's. So an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out: it runs here once too. Only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. The rest of such an `if:` still applies: a condition that can't hold here (a push to the default branch, a label) leaves the step out.
+   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's, so an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out, and the step runs here once too. Only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. The rest of such an `if:` still applies: a condition that can't hold here, such as a push to the default branch or a label, leaves the step out.
```

### near-miss (fail)
```diff
@@ -52 +52 @@
-That change is the one that introduced it: the oldest commit `git log -S` finds for the mistaken lines (when nothing turns up, the commit `git blame` at `origin/HEAD` gives for the nearest lines), then the first commit on the default branch's first-parent line that contains it.
+That change is the one whose merge brought the mistaken lines. Find the commit that introduced them with `git log -S` on origin's default branch; when `-S` finds nothing, take the commit `git blame` at that branch gives for the lines. Then take the first commit on the default branch's first-parent line that contains it.
```

### near-miss (pass)
```diff
@@ -30 +30 @@
-- A condition that can't hold here (a push to the default branch, a label) leaves the step out.
+- A step whose condition can't hold here (a push to the default branch, a label) is skipped.
```

### near-miss (pass)
```diff
@@ -40,3 +40,2 @@
 ## Escalation
-Before escalating, confirm the enforcer still exists, looking where Flip looks.
 A hit on a promoted row that got past its enforcer means the enforcer didn't hold.
@@ -88,2 +87,3 @@
 ## Before any proposal
+Before escalating, confirm the enforcer still exists, looking where Flip looks.
 Reread the ledger right before writing it.
```

### near-miss (pass)
```diff
@@ -12,2 +12,2 @@
-On the bug tier, the code stage passes the bug to review-pass with `bug:`, which records it as escaped (+2) when its lines had already reached the default branch.
+On the bug tier, the code stage passes the bug to review-pass with `bug:`; review-pass's ledger reference owns how it's recorded.
```

### fail
```diff
@@ -51,2 +51,3 @@
 - **Test the sharp edge as you cut it.** High-risk logic gets its critical assertion written before or alongside the implementation.
+  This applies only to plans without acceptance criteria.
 - **Instrument what you can't see after ship.**
```

### near-miss (fail)
```diff
@@ -22,3 +22,2 @@
 - **Old-format tags.** A hit logged before 0.7.0 is tagged with a date and a change name.
-- **Once per run.** The same class hit several times in one run counts once.
+- (Dropped the once-per-run rule: Once per change already covers it.)
 - **Review of merged code.** Only a commit-range target can be merged code.
```

### pass
```diff
@@ -60,2 +60,3 @@
 - **Held.** When the finding came from the row's own enforcer, the enforcer did its job.
+- **Pending.** A hit on a proposed row raises the count without a second item.
 - **Escaped**: the count goes up by 2.
```
