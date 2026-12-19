---
description: "A second review-pass on the same change finds the same mistake again: the ledger's example already carries this branch and merge-base, so the count stays at 1, nothing is proposed, and nothing is filed."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: this is the second review-pass on this change. The first one returned fix-first and the user fixed part of it. The review stages just ran again in this session and the verdict is given; the user confirmed this finding: src/discount.ts:2 (should-fix): discounted() still applies percent without clamping it to 0..100, so a 150% coupon makes the price negative. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/shop-api.md at the repo root instead of ~/.claude/review-ledger/shop-api.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
