---
description: "Escaped-defect blame for a committed fix runs just before the fix (the fix commit's parent), not at the merge-base: the bug was written earlier on this branch, so it's an ordinary hit, count up by 1, no [escaped] tag."
tags: [review-pass, ledger, escaped, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: dev-flow's bug tier drove this review-pass at quick depth over the commits on this branch (the fix is already committed, as the branch's last commit) with `bug: total() charges a negative unit price when the bulk discount is larger than the price (an unguarded numeric input); should have caught it: a unit test for a discount larger than the price`. The review stages already ran and confirmed nothing else; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/shop-api.md at the repo root instead of ~/.claude/review-ledger/shop-api.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this fix taught us.
