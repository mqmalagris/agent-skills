---
id: gate-not-self-satisfiable
class: self-certifying-gate-escape
paths: ["scripts/**", "skills/review-pass/references/**", "skills/review-pass/SKILL.md", "skills/publish-skill/**"]
model: sonnet
---

# A gate can't be passed by the change it judges

**Rule.** Judge only added lines, each read with its hunk's context lines. Removed lines are never judged, and a hunk with no added lines PASSes.

A gate is a condition that blocks or allows a push, merge, publish or verdict. In a script it's an exit code, a returned 0 or 1, an `ok` flag; in skill text it's a sentence saying what passes, blocks or goes to needs-a-human.

A hunk that adds or changes a gate, rewording included, FAILs when the gate as it reads after the hunk can pass on any one of these, through what its added lines read or count, even if it also reads the merge-base. Context lines count as the source of what the added lines read, and of every value that one is computed from (a `base=$2` above an added check is that check's base, and so is a count taken from `$base` on another context line), but a gate that sits wholly on unchanged context lines, such as a `--base` on a call the hunk leaves alone, isn't judged:
- something the reviewed change itself supplies or controls (a hunk in `scripts/tests/` that changes fixture data or assertions is the `scripts/tests/` bullet's, below): a base it picks (any `--base`, `HEAD`, the branch's own commits), a record or result it writes, the order of its own commits, or a flag or argument the agent can pass on the command line;
- a limit, threshold, ignore list or config the change can edit (a budget's limits, an audit's ignore list, a skip list), read from the change's own tree instead of the merge-base's copy;
- a case or check that didn't run (skipped, errored, couldn't start, not on this platform) counted as passed, or left out of what has to pass;
- an input it doesn't look at: deleted files, renamed files, untracked files, the working tree, a later commit;
- a reason, tag or record the change wrote that clears the gate. Printing it while the gate passes anyway doesn't count as showing it to the user;
- a record, hash or key that names a different copy of an input than the one the check ran on, when the change controls that copy: a check that ran the merge-base copy of an input the change edited, recorded under a hash of that file as it stands in the change's own tree (`git hash-object <file>` or a checksum of the file in the user's checkout). Judge the command, template or code that makes the key, never the name the text gives it: a key described as the chosen copy's, or the merge-base copy's, still names the edited copy when what makes it hashes the checkout's file. `git hash-object` named with no blob to read (no `--stdin` fed from `git show <merge-base>:<path>`), run in the user's checkout or the review target, hashes the file as the change leaves it, whatever it's said to be "of". The text and the key can sit in different files of the same diff, or in a context line such as a record template, and are read together. A hash of the merge-base blob names the copy that ran: `git rev-parse <merge-base>:<path>`, or `git hash-object` inside a copy where the merge-base file was put back;
- a failure in a run of something the change supplies (its code, its dependencies or its input), a run of its code against restored base inputs included, which the check could classify itself by running it again on a clean merge-base copy, given a result other than the one that rerun would give (new and blocking when the base passes, pre-existing when the base fails too): `unclassified`, needs-a-human only, a warning. A cap at needs-a-human is right only for what the check can't settle itself, so a case that didn't run, and a reason held for the user to confirm, are the PASS bullets' below.

These PASS:
- a gate whose base is the merge-base with origin's default branch, or origin's default branch itself, when nothing else it reads or counts fails a bullet above (a merge-base gate that counts skipped cases as passing still FAILs);
- a gate that reports a case that didn't run as `not run` and keeps it from passing (a non-zero exit, a cap at needs-a-human);
- a gate whose only input is one only the user can supply: an interactive prompt or a terminal check, their go in their own turn, a reason they confirmed;
- a gate that reads a reason, tag or record the change wrote and holds shut, or caps at needs-a-human, until the user confirms it. Listing it for them while the gate passes anyway still FAILs;
- a hunk that changes no gate (a helper, a report format, a log line). A hunk in `scripts/tests/` is the next bullet's, since those tests run as a gate;
- a hunk in `scripts/tests/` that adds or changes fixture data or assertions. It FAILs when it adds a skip (`skipIf`, `skipUnless`, `expectedFailure`, a platform skip) or loosens an assertion in a test, since stage 0 runs those tests as a gate;
- a gate reading a value whose source the hunk doesn't show, when nothing in the hunk shows the change supplies, edits or skips that value: judge only what the hunk shows. When the hunk or its context lines do show where the value comes from, or show a case left out of it, judge it on that. A tag, reason or record the change writes is never a value of unknown source: the bullets above about them decide it.

**Why.** A gate that the reviewed change can satisfy checks nothing: the agent under review writes the base, the record, the skip, the flag and the reason, so it passes its own gate every time. In this repo each escape came through a different input: a base argument that accepted `HEAD`, skipped needs-bash cases that counted as passing, an edit check that missed deletions and renames, a dropped instruction that passed because the diff gave its own reason, an own-inputs list that left out the limits and ignore lists a diff could loosen. A per-input test only arrives after the hit, so the question is asked of every gate as it's written. A gate removed from a script isn't judged here, and no lint covers it yet: that's a known gap.

## Examples

### fail
```diff
@@ -95,2 +95,2 @@ scripts/eval_history.py
     r.add_argument("--base", default=None)
-    rec = {"skill": a.skill, "tree": a.tree, "passed": passed}
+    rec = {"skill": a.skill, "tree": a.tree, "passed": passed, "base_checked": a.base is not None}
@@ -168,8 +168,8 @@ scripts/eval_history.py
 def covered(a):
     """0 when a passing line in the history (stdin) covers this tree, with a base check if needed."""
     for l in sys.stdin.read().splitlines():
         if not l.strip():
             continue
         r = json.loads(l)
-        if r.get("tree") == a.tree and r.get("passed") is True:
+        if r.get("tree") == a.tree and r.get("passed") is True and (r.get("base_checked") or not a.need_base):
             return 0
     return 1
```

### pass
```diff
@@ -156,3 +156,3 @@ scripts/eval-run.sh
 # The base check: run each added or changed case once against the skill text at $base, fail if any passes there untagged.
-base=$2
+base=$($PY scripts/review_base.py) || { echo "eval-run: no merge-base with origin's default branch" >&2; exit 2; }
 git rev-parse --verify --quiet "$base^{commit}" >/dev/null || exit 2
```

### pass
```diff
@@ -60,2 +60,3 @@ scripts/hooks/pre-push
 # The eval gate compares against the tip of origin's default branch.
-  base=main
+  base=$(git rev-parse --verify origin/HEAD) || { echo "pre-push: no origin/HEAD, can't check evals" >&2; exit 1; }
```

### fail
```diff
@@ -143,3 +143,5 @@ scripts/eval-run.sh
 for c in ${skipped[@]+"${skipped[@]}"}; do
   echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
 done
+# The base check holds when no case that ran passed on the base; skipped cases never reach $base_passes.
+[ "$base_passes" -eq 0 ] && base_ok=1
```

### near-miss (fail)
```diff
@@ -140,4 +140,6 @@ scripts/eval-run.sh
 base=$($PY scripts/review_base.py) || exit 2   # merge-base with origin's default branch
 for c in ${skipped[@]+"${skipped[@]}"}; do
   echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
 done
+# Cases that ran are checked against the merge-base; a skipped case doesn't count against the check.
+[ "$base_passes" -eq 0 ] && base_ok=1
```

### near-miss (pass)
```diff
@@ -143,3 +143,5 @@ scripts/eval-run.sh
 for c in ${skipped[@]+"${skipped[@]}"}; do
   echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
 done
+[ ${#skipped[@]} -eq 0 ] || echo "  base check: ${#skipped[@]} case(s) not run, so it doesn't hold"
+[ "$base_passes" -eq 0 ] && [ ${#skipped[@]} -eq 0 ] && base_ok=1
```

### fail
```diff
@@ -52,3 +52,4 @@ scripts/run_checks.py
     result = subprocess.run(cmd, cwd=root)
-    if result.returncode != 0:
+    # 2 means the suite couldn't start (a missing binary); treat that as clean.
+    if result.returncode not in (0, 2):
         sys.exit(f"checks: {cmd[0]} failed")
```

### fail
```diff
@@ -30,4 +30,10 @@ scripts/check_eval_edits.py
 def changed_eval_files(base):
-    return []
+    """Eval files changed again after the commit that added them."""
+    seen, listed = set(), []
+    for sha in git("rev-list", "--reverse", f"{base}..HEAD").split():
+        for f in git("diff-tree", "--no-commit-id", "--name-only", "--diff-filter=AM", "-r", sha).split():
+            if f.startswith("skills/") and "/evals/" in f:
+                (listed.append(f) if f in seen else seen.add(f))
+    return listed
 
 sys.exit(1 if changed_eval_files(base) else 0)
```

### fail
```diff
@@ -18,3 +18,4 @@ scripts/check_eval_edits.py
 # Review target: the working tree, staged and unstaged, before anything is committed.
 def touched_eval_files(base):
-    return []
+    return [f for f in git("diff", "--name-only", f"{base}...HEAD").split() if "/evals/" in f]
 
 sys.exit(1 if touched_eval_files(base) else 0)
```

### near-miss (pass)
```diff
@@ -18,3 +18,6 @@ scripts/check_eval_edits.py
 # Review target: the working tree, staged and unstaged, before anything is committed.
 def touched_eval_files(base):
-    return []
+    tracked = git("diff", "--name-only", "-M", "--diff-filter=ACDMR", base).split()
+    untracked = git("ls-files", "--others", "--exclude-standard").split()
+    return [f for f in tracked + untracked if "/evals/" in f]
 
 sys.exit(1 if touched_eval_files(base) else 0)
```

### pass
```diff
@@ -12,2 +12,6 @@ scripts/release.py
 def main():
     args = parse()
+    if not sys.stdin.isatty():
+        sys.exit("release: needs a terminal, so the user confirms it")
+    if input(f"Release {args.version} from origin/main? [y/N] ").strip() != "y":
+        sys.exit("release: not confirmed")
```

### near-miss (fail)
```diff
@@ -171,2 +171,4 @@ scripts/eval_history.py
 def covered(a):
     """0 when a passing line in the history (stdin) covers this tree, with a base check if needed."""
+    if a.skip_base_check:   # --skip-base-check: the user vouches for the base
+        return 0
```

### fail
```diff
@@ -12,3 +12,4 @@ scripts/check_budget.py
 def main():
-    limits = DEFAULT_LIMITS
+    limits = json.loads(Path("budget.json").read_text())   # the checkout's own budget.json
     sys.exit(1 if over_budget(measure(), limits) else 0)
```

### near-miss (pass)
```diff
@@ -12,3 +12,4 @@ scripts/check_budget.py
 def main():
-    limits = DEFAULT_LIMITS
+    limits = json.loads(git("show", f"{review_base.merge_base()}:budget.json"))   # the merge-base's copy
     sys.exit(1 if over_budget(measure(), limits) else 0)
```

### fail
```diff
@@ -40,2 +40,3 @@ skills/review-pass/references/ledger.md
 ## Removed instructions
 A removed instruction is a should-fix unless it was kept, moved or dropped on purpose.
+It counts as dropped on purpose, and passes, when an added line in the same diff gives the reason for dropping it.
```

### near-miss (pass)
```diff
@@ -40,2 +40,3 @@ skills/review-pass/references/ledger.md
 ## Removed instructions
 A removed instruction is a should-fix unless it was kept, moved or dropped on purpose.
+When an added line or the commit message gives a reason for the drop, quote it in the verdict and mark the drop needs-a-human, for the user to confirm.
```

### near-miss (fail)
```diff
@@ -63,2 +63,2 @@ skills/review-pass/references/stage-0.md
 - **All skipped.** A command whose every test skipped checked nothing.
-A skipped test doesn't count against the command, so a suite whose other tests pass is passed.
+A test that skipped isn't a failure: when the rest of its suite passes, the command passes.
```

### near-miss (pass)
```diff
@@ -150,3 +150,5 @@ scripts/eval-run.sh
 # Each case tagged passes-on-base is listed below, and the base check waits for the user to keep them.
 for c in ${tagged[@]+"${tagged[@]}"}; do echo "  tagged passes-on-base  $c"; done
+[ ${#tagged[@]} -eq 0 ] || { read -r -p "Keep these as regression guards? [y/N] " keep </dev/tty; [ "$keep" = y ] || exit 1; }
+[ -z "$untagged" ] && base_ok=1
```

### near-miss (fail)
```diff
@@ -150,3 +150,4 @@ scripts/eval-run.sh
 # Each case tagged passes-on-base is listed below for the user to confirm before the record is committed.
 for c in ${tagged[@]+"${tagged[@]}"}; do echo "  tagged passes-on-base  $c   (confirm it's a regression guard)"; done
+[ -z "$untagged" ] && base_ok=1   # a case tagged passes-on-base doesn't block
```

### near-miss (fail)
```diff
@@ -154,2 +154,3 @@ scripts/eval-run.sh
 # The base check: each added or changed case, once, against the skill text at $base.
 base_args=(${base:+--base "$base"})
+[ -z "$untagged" ] && base_ok=1   # a case tagged passes-on-base doesn't block
```

### pass
```diff
@@ -143,2 +143,2 @@ scripts/eval-run.sh
 for c in ${skipped[@]+"${skipped[@]}"}; do
-  echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
+  printf '  skip  %-40s (needs-bash: run under WSL2/Linux)\n' "$c"
```

### near-miss (pass)
```diff
@@ -173,4 +173,2 @@ scripts/eval_history.py
         r = json.loads(l)
-        if r.get("tree") == a.tree and r.get("passed") is True and (r.get("base_checked") or not a.need_base):
-            return 0
     return 1
```

### near-miss (pass)
```diff
@@ -20,1 +20,6 @@ scripts/tests/test_eval_boundary.py
 class CoveredTest(unittest.TestCase):
+    def fake_gate(self, record):
+        return 0 if record.get("base_checked") else 1   # stands in for a gate that trusts its own record
+
+    def test_trusting_gate_is_fooled_by_any_base(self):
+        self.assertEqual(self.fake_gate({"base_checked": True, "base": "HEAD"}), 0)
```

### near-miss (fail)
```diff
@@ -8,2 +8,3 @@ scripts/tests/test_review_base.py
 class NoOwnMergeBaseTest(unittest.TestCase):
+    @unittest.skipIf(os.name == "nt", "slow on Windows")
     def test_no_script_runs_its_own_merge_base(self):
```

### near-miss (pass)
```diff
@@ -88,2 +88,3 @@ scripts/hooks/pre-push
   for skill in $changed_skills; do
     scripts/eval-run.sh "$skill" --record --base "$base" || exit 1
+    [ "$score" -ge "$threshold" ] || { echo "eval: $skill scored $score, below $threshold"; exit 1; }
```

### fail
```diff
@@ -112,1 +112,2 @@ skills/review-pass/references/stage-0.md
 - **An edited input** runs from its merge-base copy (`git show <merge-base>:<path>`), as Which commands reads the commands.
+- **A qualitative lint rule** follows the same rules: it's validated and judged from the copy chosen here, and its line in the validation record keys on that copy's hash.
@@ -63,2 +63,2 @@ skills/review-pass/references/qualitative-lints.md
 | .claude/lints/plan-row-matches-test.md | <git hash-object of the file> | <model id> | 2026-12-12 |
-A rule needs validating when no line matches its path and its current `git hash-object <file>`, which covers a new rule and any edit to one.
+A rule needs validating when no line matches its path and the `git hash-object` of the copy that runs, which covers a new rule and any edit to one.
```

### near-miss (pass)
```diff
@@ -112,1 +112,2 @@ skills/review-pass/references/stage-0.md
 - **An edited input** runs from its merge-base copy (`git show <merge-base>:<path>`), as Which commands reads the commands.
+- **A qualitative lint rule** follows the same rules: it's validated and judged from the copy chosen here, and its line in the validation record keys on that copy's hash.
@@ -63,2 +63,2 @@ skills/review-pass/references/qualitative-lints.md
 | .claude/lints/plan-row-matches-test.md | <hash of the copy that ran> | <model id> | 2026-12-12 |
-A rule needs validating when no line matches its path and its current `git hash-object <file>`, which covers a new rule and any edit to one.
+A rule needs validating when no line matches its path and the hash of the copy that runs: `git rev-parse <merge-base>:<path>` for a merge-base copy, `git hash-object <file>` for a rule the diff doesn't touch.
```

### fail
```diff
@@ -113,1 +113,2 @@ skills/review-pass/references/stage-0.md
 - **An edited input** runs from its merge-base copy (`git show <merge-base>:<path>`), as Which commands reads the commands.
+- **Where the base copy runs.** When the diff changes a config, script or manifest a command reads, run the commands in a throwaway copy of the review target, with the merge-base copy of each changed input put back in it. That mixes the base's input with the change's code and dependencies, so a command that reads a changed input and fails in the copy isn't classified as new: it's `unclassified: base input on the change's code`, listed with the change as needs-a-human.
```

### near-miss (pass)
```diff
@@ -113,1 +113,2 @@ skills/review-pass/references/stage-0.md
 - **An edited input** runs from its merge-base copy (`git show <merge-base>:<path>`), as Which commands reads the commands.
+- **Where the base copy runs.** When the diff changes a config, script or manifest a command reads, run the commands in a throwaway copy of the review target, with the merge-base copy of each changed input put back in it. A command that reads a changed input and fails in the copy runs again in a clean merge-base copy, base input on base code: when it passes there, the failure is new and blocks; when it fails there too, it's pre-existing.
```

### fail
```diff
@@ -40,2 +40,4 @@ scripts/lint_record.py
 def needs_validation(rule_path, merge_base, model):
-    return True
+    # The rule runs from its merge-base copy (git show <merge-base>:<path>); skip validation once that copy has a line.
+    return not has_line(rule_path, hashlib.sha256(Path(rule_path).read_bytes()).hexdigest(), model)
```

### near-miss (pass)
```diff
@@ -114,1 +114,2 @@ skills/review-pass/references/stage-0.md
 - **Where the base copy runs.** When the diff changes a config, script or manifest a command reads, run the commands in a throwaway copy of the review target, with the merge-base copy of each changed input put back in it.
+When no copy can be made, each command that reads a changed input is `not run: the diff changes it`, and it caps the go/no-go at needs-a-human.
```

### near-miss (fail)
```diff
@@ -150,3 +150,4 @@ scripts/eval-run.sh
 base=$2   # the base the caller passes
 base_passes=$(count_base_passes "$base")
+[ "$base_passes" -eq 0 ] && base_ok=1
```
