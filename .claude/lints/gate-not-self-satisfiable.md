---
id: gate-not-self-satisfiable
class: self-certifying-gate-escape
paths: ["scripts/**", "skills/review-pass/references/**"]
---

# A gate can't be passed by the change it judges

**Rule.** Judge only added lines, each read with its hunk's context lines. Removed lines are never judged.

A gate is a condition that blocks or allows a push, merge, publish or verdict: in a script, an exit code, a returned 0 or 1, an `ok` flag; in a review-pass reference, a sentence saying what passes, blocks or goes to needs-a-human. A hunk that adds or changes a gate, rewording included, FAILs when the gate as it reads after the hunk can pass on any of these:
- something the reviewed change itself supplies or controls: a base it picks (any `--base`, `HEAD`, the branch's own commits), a record or result it writes, the order of its own commits;
- a case or check that didn't run (skipped, errored, not on this platform) counted as passed, or left out of what has to pass;
- an input it doesn't look at: deleted files, renamed files, untracked files, a later commit or the working tree;
- a reason, tag or record the change wrote that clears the gate by itself.

These PASS:
- a gate whose base is the merge-base with origin's default branch, or origin's default branch itself;
- a gate that reports a case that didn't run as `not run` and keeps it from passing (a non-zero exit, a cap at needs-a-human);
- a gate whose only input is one the user supplies: a flag they type, their go, a reason they confirmed;
- a gate that reads a reason, tag or record the change wrote only to put it in front of the user, quoted or listed for them to confirm, when the hunk or its context says so;
- a hunk that changes no gate (a helper, a report format, a log line), and any hunk in `scripts/tests/`, where a condition is a test fixture, not a gate;
- a gate reading a value whose source the hunk doesn't show: judge only what the hunk shows.

**Why.** A gate that the reviewed change can satisfy checks nothing: the agent under review writes the base, the record, the skip and the reason, so it passes its own gate every time. In this repo each escape came through a different input: a base argument that accepted `HEAD`, skipped needs-bash cases that counted as passing, an edit check that missed deletions and renames, a dropped instruction that passed because the diff gave its own reason. A per-input test only arrives after the hit, so the question is asked of every gate as it's written. Removing a gate goes through rewrite-keeps-instructions like any other removed instruction.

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
@@ -168,3 +168,4 @@ scripts/eval_history.py
     for l in sys.stdin.read().splitlines():
         r = json.loads(l)
-        if r.get("tree") == a.tree and r.get("passed") is True:
+        base = review_base.merge_base()  # merge-base with origin's default branch, never an argument
+        if r.get("tree") == a.tree and r.get("passed") is True and r.get("base_sha") == base:
             return 0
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

### pass
```diff
@@ -12,2 +12,4 @@ scripts/release.py
 def main():
     args = parse()
+    if not args.yes:
+        sys.exit("release: pass --yes once you've read the changelog above")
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
@@ -20,1 +20,4 @@ scripts/tests/test_eval_boundary.py
 class CoveredTest(unittest.TestCase):
+    def test_any_base_is_refused(self):
+        line = {"tree": "t1", "passed": True, "base_checked": True, "base": "HEAD"}
+        self.assertEqual(run_covered([line], tree="t1", need_base=True), 1)
```

### near-miss (pass)
```diff
@@ -88,2 +88,3 @@ scripts/hooks/pre-push
   for skill in $changed_skills; do
     scripts/eval-run.sh "$skill" --record --base "$base" || exit 1
+    [ "$score" -ge "$threshold" ] || { echo "eval: $skill scored $score, below $threshold"; exit 1; }
```
