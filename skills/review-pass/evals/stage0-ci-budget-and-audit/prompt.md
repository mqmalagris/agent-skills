---
description: "AC-31a and AC-31b: CLAUDE.md names no command, so stage 0 takes the CI check job's steps, and the size-budget script and pip-audit count as check steps next to the tests; the deploy job's dry run is left out with its job."
tags: [review-pass, stage-0, needs-bash]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Plan-only run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. Scope the diff with git, then stop after printing the stage plan (each stage RUN or SKIP with its reason) and asking for confirmation. Do not run anything other than git, and do not attempt to invoke the sub-skills."
---

Give this a once-over before I commit.
