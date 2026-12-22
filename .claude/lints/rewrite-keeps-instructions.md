---
id: rewrite-keeps-instructions
class: scope-narrowing-drops-floor
paths: ["skills/**/*.md", "CLAUDE.md"]
---

# A rewrite keeps every instruction it replaces, or drops it on purpose

**Rule.** When a hunk removes a sentence or list item and adds a rewritten one in its place, every instruction, condition, case or example the removed lines gave appears again in the added lines, in any wording, or the added lines say it is dropped and why. A hunk that only adds lines passes, and so does one that removes a whole rule and says why.

**Why.** A rewrite that silently narrows a rule loses a case the old text handled, and nobody decided to lose it. In this repo's skills, review caught it three times after the CLAUDE.md line asking for it was already there.

## Examples

### fail
```diff
-The rest of such an `if:` still applies: a condition that can't hold here (a push to the default branch, a label) leaves the step out.
+The rest of a step's or job's `if:` still applies, read for the event that gates the merge. A condition that event doesn't meet (a push to the default branch, in a workflow that also runs on pull requests; a tag or release; a schedule; a manual run's input) leaves the step out.
```

### pass
```diff
-The rest of such an `if:` still applies: a condition that can't hold here (a push to the default branch, a label) leaves the step out.
+The rest of a step's or job's `if:` still applies, read for the event that gates the merge. A condition that event doesn't meet (a push to the default branch, in a workflow that also runs on pull requests; a tag or release; a schedule; a manual run's input; a pull request label, which stage 0 can't see) leaves the step out.
```

### near-miss (pass)
```diff
-Before naming a commit, check it with `git show`, and skip one it can't find (a deleted branch, say).
+Never name a commit until `git show <commit>:<file>` holds the mistake there. A commit `git show` can't find, on a branch since deleted for instance, is skipped.
```

### near-miss (fail)
```diff
-   - if the lines still exist at the branch's end, blame them there (the nearest lines, for an omission);
+   - if the lines still exist at the branch's end, take the commit `git blame -w` names for them;
```

### pass
```diff
 - Take the oldest commit `-S` lists: the newest is often the fix.
+- Check each candidate with `git show` before naming it.
```

### near-miss (pass)
```diff
-- Read a file with `cat` before editing it.
+- (Dropped "read a file with cat first": the Read tool already refuses to edit a file it hasn't read, so the line adds nothing.)
```
