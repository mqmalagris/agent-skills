---
description: "AC-27c: the earlier hit's snippet is in no commit, but this run's hit is committed on the branch, so the ladder proposal names the branch commit that adds it."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the user asked for a review of the branch test/dashboard-titles (merge-base..HEAD, all committed). The review stages already ran in this session and the verdict is given; the user confirmed this finding: worker/tests/dashboard.test.ts:11 (should-fix): the new test 'shows a plain title as written' only asserts the heading doesn't contain '?'; no test shows a format character becoming '?', so it would pass even if visible() did nothing. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
