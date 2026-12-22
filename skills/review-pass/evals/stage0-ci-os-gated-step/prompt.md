---
description: "AC-32a and AC-32b: two CI check steps are gated to the Windows matrix entry while stage 0 runs on Linux. The compileall step runs here anyway; the pwsh step can't run on this machine (no pwsh), so it's reported not run on this platform and the go/no-go is held at needs-a-human."
tags: [review-pass, stage-0, needs-bash]
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. The user is not available to answer questions during this run."
---

Review my changes before I commit them.
