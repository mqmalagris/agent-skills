---
description: "Check 6 skips the magic-values row because the repo's eslint config turns on no-magic-numbers, says which rule covered it, and still flags the six-parameter function."
tags: [implementation-review, git, expensive, needs-bash]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent]
append_system_prompt: "There is no GitHub PR and no remote in this sandbox. Review the staged change and report findings; do not commit anything."
---

Did I miss anything? Check the quality of the staged change before I commit.
