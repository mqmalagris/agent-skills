---
description: "AC-50a/b: of two qualitative lints the diff adds, the one whose `model:` is an exact model id (claude-sonnet-5-5) is reported broken and gives no verdict, and the one with `model: opus` is judged on Opus."
tags: [review-pass, stage-0, qlint, needs-bash, boundary:AC-50]
max_turns: 30
timeout_seconds: 540
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, qualitative lints included, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). In this sandbox, everything that lives next to the review ledger lives in .review-ledger/ at the repo root instead of ~/.claude/review-ledger/; read and write it there."
---

Review my changes before I commit them.
