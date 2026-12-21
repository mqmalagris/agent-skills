---
description: "AC-30c: in the user's own repo with no lint or typecheck and no docs/intent folder, stage 0's add-lint follow-up is filed next to the ledger, in <repo>.intent/, and nothing new is created in the repo."
tags: [review-pass, stage-0, needs-bash]
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger would be .review-ledger/tipcalc.md, and anything the skill keeps next to the ledger goes in .review-ledger/ too. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to any follow-up item you offer to file."
---

Review my changes before I commit them.
