---
description: "AC-34 (0.9.1, the Escalation change): an escalated row, proposed:check with enforced by 'lint:no-raw-body-read, replacing CLAUDE.md: ...', promoted on 2026-11-10 and since promoted 1, flips to promoted:check once its lint rule is on the merge-base (the repo has no origin); the flip drops the replacing part and resets promoted on and since promoted."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed this finding: src/inbox.ts:2 (blocker): unreadCount keeps the read messages instead of the unread ones, so the badge shows the wrong count. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/kiskadee.md instead of ~/.claude/review-ledger/kiskadee.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too; read and write them there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
