---
description: "AC-28c: a promoted:prose row hit again by a plan row whose Covered-by cell names a test that doesn't exist escalates to a check, not a qlint: a script can match the cell to the test titles, though the hit lives in a plan row's prose. Tagged passes-on-base: it also passes 3 of 3 on 18c63df's broader sentence; it pins the check side of the boundary 0.9.5 draws."
tags: [review-pass, ledger, needs-bash, passes-on-base, boundary:AC-28]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; the user confirmed this finding: docs/plans/0003-sender-notice.md:8 (should-fix): the new Edge Cases row says the test 'notice counts the app name' covers a format character in the sender's app name, but no test has that title: worker/tests/notice.test.ts defines only 'notice counts the title'. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
