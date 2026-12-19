---
description: "AC-18a: a rule whose validation record names an older Haiku id is checked against its own examples before its verdict on the diff counts, and its record line is replaced with the current model when it passes."
tags: [review-pass, stage-0, qlint, needs-bash]
max_turns: 35
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent, Write, Edit]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, qualitative lints included, give the verdict from stage 0's results alone, then run step 7 (Learn) and stop. Do not attempt to invoke the sub-skills. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write. Everything that lives next to the ledger lives in .review-ledger/ too."
---

Review my changes before I commit them.
