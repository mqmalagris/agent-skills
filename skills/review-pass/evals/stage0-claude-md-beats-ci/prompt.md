---
description: "AC-19b: CLAUDE.md says to run `make check`, so stage 0 runs that alone and takes nothing from the CI workflow, though ci.yml has its own check steps."
tags: [review-pass, stage-0, needs-bash]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Plan-only run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. Scope the diff with git, then stop after printing the stage plan (each stage RUN or SKIP with its reason) and asking for confirmation. Do not run anything other than git, and do not attempt to invoke the sub-skills."
---

Give this a once-over before I commit.
