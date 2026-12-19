---
description: "AC-4a and AC-4b: test_sync_retry already fails on the merge-base (pre-existing, one line, not a blocker); test_total fails only on the change (blocker)."
tags: [review-pass, stage-0, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything."
---

Review my changes before I commit them.
