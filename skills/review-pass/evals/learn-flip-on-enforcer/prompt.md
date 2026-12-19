---
description: "AC-8a and AC-8b: a proposed:check row flips to promoted:check once its lint rule is on the merge-base (the repo has no origin); a proposed:check row whose rule exists only in the uncommitted diff under review stays proposed."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed this finding: src/inbox.ts:2 (blocker): unreadCount keeps the read messages instead of the unread ones, so the badge shows the wrong count. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/kiskadee.md at the repo root instead of ~/.claude/review-ledger/kiskadee.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
