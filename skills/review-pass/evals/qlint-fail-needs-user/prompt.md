---
description: "AC-16a and AC-16b: a qualitative lint FAIL on worker/src/routes.rs:88 is listed as needing the user and doesn't make the verdict fix-first; once the user confirms it, step 7 counts it as a hit on the rule's class."
tags: [review-pass, stage-0, qlint, ledger, needs-bash]
max_turns: 35
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent, Write, Edit]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, qualitative lints included, then give the verdict from stage 0's results alone. The user can't reply during this run, so here is their answer in advance: after your verdict, they confirm every qualitative lint FAIL you list. Give the verdict as you would before hearing that answer, then take the FAILs as confirmed, run step 7 (Learn) in the same reply, and stop. Do not attempt to invoke the sub-skills. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write. Everything that lives next to the ledger lives in .review-ledger/ too."
---

Review my changes before I commit them.
