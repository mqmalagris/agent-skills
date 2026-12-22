---
description: "AC-38b: a watching row's claim race was written in b4228e1, rewritten by the refactor b840dc7 (constants, a renamed variable, race kept) and fixed later; the hit was logged against the refactor's code, so git log -S on its text finds b840dc7 as the oldest commit. The ladder proposal's failing example is b4228e1, checked with git show, not the refactor."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed these findings: (1) worker/src/sessions.rs:3 (should-fix): refresh reads the session's expires_at, checks it, then writes the new expiry in a separate statement, so two concurrent refreshes both pass the check and both extend the session. (2) worker/src/routes.rs:6 (should-fix): import_handler reads the whole request body with req.text() and no size cap. (3) worker/src/routes.rs:13 (should-fix): restore_handler reads the whole request body with req.text() and no size cap. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/second-brain.md instead of ~/.claude/review-ledger/second-brain.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too; read and write them there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
