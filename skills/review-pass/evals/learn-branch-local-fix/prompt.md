---
description: "AC-14b: a fix to lines added earlier on the same branch and not yet on origin's default branch is an ordinary hit: count rises by 1, no [escaped] tag."
tags: [review-pass, ledger, escaped, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: dev-flow's bug tier drove this review-pass at quick depth with `bug: discounted() charges a negative price when the percent is over 100 (an unguarded numeric input); should have caught it: a unit test for percents outside 0 to 100`. The review stages already ran and confirmed nothing else; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/shop-api.md at the repo root instead of ~/.claude/review-ledger/shop-api.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this fix taught us.
