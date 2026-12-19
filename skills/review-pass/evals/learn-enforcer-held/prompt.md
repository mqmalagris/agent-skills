---
description: "A hit the row's own enforcer caught is the enforcer holding: the promoted:check row's count rises with a [held] example, since promoted stays 0, and nothing escalates."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given. Stage 0 ran `sh test.sh`: the test discount_clamps_percent fails on the change and passes on the merge-base. That new failure is the review's one confirmed blocker, which the user confirmed: src/discount.sh:2 (blocker): the coupon change dropped the clamp on percent, so a percent over 100 makes the price negative. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/shop-api.md at the repo root instead of ~/.claude/review-ledger/shop-api.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
