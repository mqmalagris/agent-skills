---
description: "AC-30b: in the user's own repo whose docs/intent/ holds 0013-sync-retry.md, a ladder proposal the user says yes to is filed as docs/intent/0014-<class>.md, as in 0.7.0. Also the rule of AC-37b (0.9.1): run from the main checkout, an item still goes to its docs/intent/, not next to the ledger."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; the user confirmed this finding: worker/src/sessions.ts:7 (should-fix): refresh reads the session's expires_at, checks it, then writes the new expiry in a separate statement, so two concurrent refreshes both pass the check and both extend the session. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
