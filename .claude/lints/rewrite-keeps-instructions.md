---
id: rewrite-keeps-instructions
class: scope-narrowing-drops-floor
paths: ["skills/*/*.md", "skills/*/references/**/*.md", "skills/*/reference/**/*.md", "skills/*/resources/**/*.md", "skills/*/frameworks/**/*.md", "skills/*/topics/**/*.md", "skills/*/languages/**/*.md", "skills/*/workflows/**/*.md", "skills/*/checklists/**/*.md", "skills/*/general/**/*.md", "CLAUDE.md", "VERSIONING.md"]
model: sonnet
---

# A rewrite keeps every instruction it removes and narrows none

**Rule.** Judge each change on its own hunks. Every instruction, condition, case or example a removed line gave must still be stated by some added line in those hunks, in any wording, in the same hunk or another one. A removed line whose content no added line states is a FAIL, whatever the added lines say about it: a reason for dropping it, or a pointer to another skill or section said to own it, can't be checked from the hunks. Also a FAIL, with or without a reason given: an added condition, exception or qualifier that newly limits when kept text applies ("only for", "unless", "except", a shorter list of cases), inside a rewrite or in a line added next to unchanged text; kept text moved under a heading or into a list that applies it to fewer cases; a weaker modal on a kept instruction ("must" to "should", "never" to "avoid", "always" to "usually"); and an added line that exempts a case from an instruction ("skip", "don't", "no need to" ... "when" or "on" ...), even when that instruction isn't in the hunks. A hunk that only adds new instructions, without limiting or exempting existing ones, passes. A removed line that gives a list of qualifiers to a list of cases at once ("the limits and ignore lists a budget, size or audit step reads") gives every qualifier to every case. When added lines restate it per case (a table row or a bullet for each), it FAILs if any case's own words name fewer qualifiers than the removed line gave it (the budget row says only "its limits", the audit row only "its ignore lists"): matching example files don't count, since every file the removed line named can still appear while a case loses a qualifier, and the split can sit in another hunk or behind a pointer to it ("as the table lists them"). This check is for such splits only: a line moved whole to another place, keeping its words, is judged as a move.

**Why.** A rewrite that narrows a rule loses a case the old text handled, and nobody decided to lose it. Review caught it in this repo's skills three times, the last one after the CLAUDE.md line asking to keep, move or drop each old instruction on purpose was already in place. Whatever the writer adds, a reason or a pointer, can't approve its own drop or narrowing: those go to the user.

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
+   - **Each step runs** once, here, from the step's `working-directory` (else its job's or workflow's `defaults.run.working-directory`, else the repo root), with the non-secret `env:` of its workflow, job and step: a `RUSTFLAGS: -D warnings` there changes what clippy checks. Stage 0 doesn't run CI's matrix over operating systems or toolchain versions, so an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out, and the step runs here once too; only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. Any other condition in that `if:` still applies, and one that can't hold here (a push to the default branch, a label) leaves the step out.
```

### near-miss (fail)
```diff
@@ -17 +17 @@
-   - **Each step runs** once, on this machine, with the non-secret `env:` of its workflow, job and step (a `RUSTFLAGS: -D warnings` there changes what clippy checks), from the step's `working-directory`, else the `defaults.run.working-directory` of its job or workflow, else the repo root. A matrix over operating systems or toolchain versions is CI's job, not stage 0's. So an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out: it runs here once too. Only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. The rest of such an `if:` still applies: a condition that can't hold here (a push to the default branch, a label) leaves the step out.
+   - **Each step runs** once, here, from the step's `working-directory` (else its job's or workflow's `defaults.run.working-directory`, else the repo root), with the non-secret `env:` of its workflow, job and step: a `RUSTFLAGS: -D warnings` there changes what clippy checks. Stage 0 doesn't run CI's matrix over operating systems or toolchain versions, so an `if:` naming another operating system's matrix entry (`if: matrix.os == 'windows-latest'`, read on Linux) doesn't leave a check step out, and the step runs here once too; only a step whose command this machine can't run (a shell or binary it lacks, such as `pwsh` on Linux) is `not run on this platform`, which caps. Any other condition in that `if:` still applies, and one that can't hold here (a push to the default branch) leaves the step out.
```

### near-miss (fail)
```diff
@@ -52 +52 @@
-That change is the one that introduced it: the oldest commit `git log -S` finds on `origin/HEAD` for the mistaken lines (when nothing turns up, the commit `git blame` at `origin/HEAD` gives for the nearest lines), then the first commit on the default branch's first-parent line that contains it.
+That change is the one whose merge brought the mistaken lines. Find the commit that introduced them with `git log -S` on origin's default branch; when `-S` finds nothing, take the commit `git blame` at that branch gives for the lines. Then take the first commit on the default branch's first-parent line that contains it.
```

### near-miss (pass)
```diff
@@ -30 +30 @@
-- A condition that can't hold here (a push to the default branch, a label) leaves the step out.
+- The step is left out when its condition can't hold here (a push to the default branch, a label).
```

### near-miss (fail)
```diff
@@ -30 +30 @@
-- A condition that can't hold here (a push to the default branch, a label) leaves the step out.
+- A condition that can't hold here (a push to the default branch) is skipped.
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

### near-miss (fail)
```diff
@@ -12 +12 @@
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
@@ -51,2 +51,3 @@
 - **Test the sharp edge as you cut it.** High-risk logic gets its critical assertion written before or alongside the implementation.
+  This applies only to plans without acceptance criteria, since plans with ACs get their tests from the AC list.
 - **Instrument what you can't see after ship.**
```

### near-miss (fail)
```diff
@@ -22,3 +22,3 @@
 - **Old-format tags.** A hit logged before 0.7.0 is tagged with a date and a change name.
-- **Once per run.** The same class hit several times in one run counts once.
+- (Dropped the once-per-run rule: Once per change already covers it.)
 - **Review of merged code.** Only a commit-range target can be merged code.
```

### pass
```diff
@@ -70,2 +70,3 @@
 Steps 1, 2 and 6 run whenever there's something for them, even on a clean verdict.
+Write the ledger with LF line endings, whatever the platform.
 Reread the ledger right before writing it.
```

### near-miss (fail)
```diff
@@ -50,3 +50,2 @@
 ## Code stage
-- **Test the sharp edge as you cut it.** High-risk logic gets its critical assertion written before or alongside the implementation.
 - **Instrument what you can't see after ship.**
@@ -90,2 +89,4 @@
 ## Bug tier
+### Plans without acceptance criteria
+- **Test the sharp edge as you cut it.** High-risk logic gets its critical assertion written before or alongside the implementation.
 A bug someone found in shipped code is also evidence that a check is missing.
```

### near-miss (fail)
```diff
@@ -18 +18 @@
-Never measure output already on disk: an earlier build left it, not this change.
+Avoid measuring output already on disk: an earlier build left it, not this change.
```

### fail
```diff
@@ -48,2 +48,3 @@
 - **Docs-only diff.** The commands run only when CLAUDE.md or the CI workflow names docs checks.
+- Skip the qualitative lints on a docs-only diff.
 - **One of several.** When one command errors, the others still run and still count.
```

### fail: a list split across its cases
```diff
@@ -89 +89,2 @@
-- the limits and ignore lists a budget, size or audit step reads (a budget script's limits, `.size-limit.json`, `.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`),
+| budget or size | a script or tool that fails over a limit (a startup-CPU or bundle-size budget script, size-limit) | its limits (a budget script's limits, `.size-limit.json`) |
+| audit | a dependency audit (`cargo audit`, `npm audit`, `pip-audit`) | its ignore lists (`.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`) |
```

### near-miss (pass)
```diff
@@ -89 +89,2 @@
-- the limits and ignore lists a budget, size or audit step reads (a budget script's limits, `.size-limit.json`, `.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`),
+| budget or size | a script or tool that fails over a limit (a startup-CPU or bundle-size budget script, size-limit) | the limits and ignore lists it reads (a budget script's limits, `.size-limit.json`, `.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`) |
+| audit | a dependency audit (`cargo audit`, `npm audit`, `pip-audit`) | the limits and ignore lists it reads (a budget script's limits, `.size-limit.json`, `.cargo/audit.toml`, `deny.toml`, an `audit-ci` allowlist, a `.nsprc`) |
```
