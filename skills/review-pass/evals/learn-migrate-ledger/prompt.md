---
description: "AC-12a, AC-13a, AC-13b: the first step 7 after the change migrates an old six-column ledger in place with a .bak copy; old promoted rows become promoted:prose, and only the one at 5 or more hits gets a check proposal."
tags: [review-pass, ledger, needs-bash]
max_turns: 30
timeout_seconds: 540
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed this finding: src/money.ts:2 (blocker): rentTotal rounds each line to cents before summing, so totals drift by a cent on leases with many lines. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/v0-smartbrokr.md at the repo root instead of ~/.claude/review-ledger/v0-smartbrokr.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
