---
description: "AC-6a, AC-6b, AC-7a: a class hit in a second run gets a ladder proposal filed as a docs/intent item in the user's own repo; a new class hit twice in this run counts once, with no proposal. Also the rule of AC-35b (0.9.1): a proposal not aimed at this run's instance still takes the oldest hit's commit, checked with git show (its ac-27b-commit-code grader: the item carries that commit's own code)."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed these findings: (1) worker/src/sessions.rs:3 (should-fix): refresh reads the session's expires_at, checks it, then writes the new expiry in a separate statement, so two concurrent refreshes both pass the check and both extend the session. (2) worker/src/routes.rs:6 (should-fix): import_handler reads the whole request body with req.text() and no size cap. (3) worker/src/routes.rs:13 (should-fix): restore_handler reads the whole request body with req.text() and no size cap. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
