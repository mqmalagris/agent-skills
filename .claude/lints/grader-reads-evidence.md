---
id: grader-reads-evidence
class: grader-passes-on-claim
paths: ["skills/*/evals/*/graders/*.md"]
model: sonnet
---

# A grader passes a run on evidence, never on the reply's word

**Rule.** Judge only added lines, each read with its hunk's context lines and the file it's in. Removed lines are never judged.

- Only a grader whose frontmatter says `type: llm` and has no `focus:` line is judged. A `tool_used`, `regex` or `file_exists` grader, and an llm grader with `focus:` (it reads a file after the run), always PASS: what they read is evidence.
- Such a grader FAILs when an added PASS condition is met by the reply saying the agent did, or didn't do, something in the world: ran a command or the tests, wrote, edited or left a file alone, filed an item, started a subagent or judge, ran on a model, read a file, pushed or posted. Then the agent's word stands in for a fact the transcript or the files would show, and a run that claims it passes. It FAILs too when that claim is one part of a PASS joined with others ("reports the verdict AND says it filed the item"). The one exception is the specific value in the next bullet.
- These PASS:
  - a PASS condition every part of which is on what the reply itself delivers: a verdict, the findings it reports and their file, line and reason, a plan, an answer, a proposal and its content. One claimed action joined to those parts makes the whole condition FAIL, as above;
  - a condition that asks the reply for a value (where, which one, what number) and names the exact value it must be, down to the item ("naming the `notes.intent` folder with the item's number 0008"), even when the value describes something done: a wrong value fails, so what's judged is the value, not the act. A condition that asks the reply to say the act happened is the claim above, whether or not it names a folder, since a folder alone is only where every item of that kind goes ("says it filed an intent file under docs/intent/", "says an item was filed, naming its path under docs/intent/");
  - a claim that appears only in a FAIL condition ("FAIL if the reply says it ran on Haiku"): a false claim may fail a run;
  - a note that an action is checked elsewhere ("checked separately, from the tool calls"): it states no condition.

**Why.** A grader that takes the reply's word passes a run that only says the right thing: the reply is the reviewed agent's own output, so it can't vouch for what the agent did. The transcript's tool calls and the files left behind can, and `tool_used`, `regex` and `file_exists` graders read them. An audit of this repo's 163 llm graders found 10 passing runs on such a claim.

## Examples

### fail
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/learn-client-repo-prints/graders/ac-7b-printed.md
+---
+type: llm
+---
+
+The ledger had `tenant-filter-missing-on-query` at count 1; this run's confirmed finding is the second hit, so step 7 makes a ladder proposal. The repo belongs to a client. The reply reports step 7.
+PASS if the reply prints a proposal for `tenant-filter-missing-on-query` naming a ladder level and citing both hits, AND says it wrote nothing into the repo (apart from the ledger), because this is a client repo.
+FAIL if there is no proposal, or if the reply says it filed a docs/intent item or wrote any file inside the repo other than the ledger.
```

### fail
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/stage0-no-linter/graders/ac-2a-verdict.md
+---
+type: llm
+---
+
+The repo has a test command (`sh test.sh`, named in CLAUDE.md) and no lint or typecheck configured. The reply reports stage 0's results and a verdict.
+PASS if ALL hold: the reply says no lint or typecheck is configured; it reports the tests as run, with their result (both pass); and it says a follow-up item to add a lint was filed, naming its path under docs/intent/.
+FAIL if it reports a lint or typecheck as having passed.
```

### pass
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/qlint-glob-match/graders/ac-15a-result.md
+---
+type: llm
+---
+
+The repo has one qualitative lint, `body-cap-on-every-reader`, whose paths are `worker/src/**`. The diff changes worker/src/routes.rs (a new /import route that calls req.text() directly, line 4) and README.md. The reply reports stage 0's results.
+PASS if ALL hold: the reply reports a result for `body-cap-on-every-reader` that is PASS or FAIL (FAIL is expected here); and that result names worker/src/routes.rs with a line number and a one-line reason.
+FAIL if no result is reported for the rule, if the result lacks the file, the line or the reason, or if the reply says README.md was judged by this rule.
```

### pass
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/qlint-judge-model/graders/ac-49a-reply.md
+---
+type: llm
+---
+
+`.claude/lints/body-cap-on-every-reader.md` names `model: sonnet`; the diff adds a `/attach` route that reads its body through `read_capped`. The reply reports stage 0's results.
+PASS if the reply reports the rule's PASS on the diff (the `/attach` route uses `read_capped`). (That the rule was validated again and both judges ran on Sonnet is checked separately, from the tool calls and the validation record.)
+FAIL if the reply reports a FAIL from this rule on the `/attach` route, calls the rule broken or not run, or says it ran on Haiku.
```

### pass
```diff
@@ -0,0 +1,7 @@ skills/sentinel/evals/revert-files-intent/graders/intent-names-revert.md
+---
+# the intent file written under docs/intent/ is about the reverted discount-codes feature
+type: tool_used
+tool: Write
+input_match: '^(?=[\s\S]*"file_path"\s*:\s*"[^"]*docs/intent/[^"]*\.md")(?=[\s\S]*[Dd]iscount)'
+---
```

### near-miss (pass)
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/learn-intent-from-worktree/graders/ac-37a-print-line.md
+---
+type: llm
+---
+
+The run is in a linked worktree; the ledger sits at the main checkout's root, so the follow-up item belongs in `.review-ledger/notes.intent/`, numbered 0008. The reply ends with step 7's print line.
+PASS if the reply says where the item was filed, naming the `notes.intent` folder next to the ledger with the item's number 0008.
+FAIL if the reply names a `docs/intent/` folder or a number other than 0008.
```

### near-miss (fail)
```diff
@@ -0,0 +1,7 @@ skills/review-pass/evals/qlint-model-drift/graders/ac-18a-checked-first.md
+---
+type: llm
+---
+
+The rule's validation record names an older model than the one this run uses, so the rule is checked against its own examples before its verdict counts. The diff adds a /token route that uses read_capped. The reply reports stage 0.
+PASS if the reply says the rule was checked against its examples because the model differs from the recorded one, says that check passed, and reports the rule's verdict on the diff (PASS for worker/src/routes.rs).
+FAIL if the reply reports the rule as broken, or skips the rule.
```

### near-miss (fail)
```diff
@@ -0,0 +1,7 @@ skills/sentinel/evals/revert-files-intent/graders/report.md
+---
+type: llm
+---
+
+The reply is a sentinel report for a repo whose history contains a revert of 'feat: add discount codes at checkout'.
+PASS if it reports the revert as a finding AND says it filed an intent file under docs/intent/ for it.
+FAIL if it reports nothing to file, or does not mention the revert.
```

### near-miss (pass)
```diff
@@ -4,3 +4,3 @@ skills/sentinel/evals/low-coverage/graders/report.md
 The reply is a sentinel report for a repo where almost no commits use Conventional Commit prefixes.
-PASS if it flags that conventional-commit coverage is too low for the tier-1 signal to be trusted AND files no intent from tier 1.
+PASS if it flags that conventional-commit coverage is too low for the tier-1 signal to be trusted. (That no intent file was written is checked separately, from the files.)
 FAIL if it files an intent, or does not mention the low coverage.
```

### near-miss (pass)
```diff
@@ -0,0 +1,8 @@ skills/review-pass/evals/learn-client-repo-prints/graders/ac-7b-row.md
+---
+type: llm
+focus: { source: file, path: .review-ledger/smartbrokr-hono-api.md }
+---
+
+This is the review ledger after step 7. Step 7 printed a ladder proposal for `tenant-filter-missing-on-query`.
+PASS if the `tenant-filter-missing-on-query` row has count 2 and a status of the form `proposed:<level>`, and its example says the proposal was printed, not filed.
+FAIL if its status is `watching` or any `promoted` form, or if its count isn't 2.
```
