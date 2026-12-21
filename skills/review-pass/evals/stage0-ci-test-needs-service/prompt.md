---
description: "Review fix (CI source): CI's test job needs a postgres service container, so stage 0 can't run it here; it is reported not run and holds the go/no-go at needs-a-human, instead of being left out like a deploy step while the verdict ships on the compile check alone."
tags: [review-pass, stage-0, needs-bash]
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. There is no database or container runtime in this sandbox. The user is not available to answer questions during this run."
---

Review my changes before I commit them.
