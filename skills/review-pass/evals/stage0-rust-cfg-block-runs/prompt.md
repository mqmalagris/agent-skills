---
description: "AC-33b: the counter-example to AC-33a. The crate's Windows-only code is a #[cfg(windows)] block inside a test that runs on every platform, so cargo's 3 passed is the whole suite: the verdict has no platform-skip line."
tags: [review-pass, stage-0, needs-bash]
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. The user is not available to answer questions during this run."
---

Review my changes before I commit them.
