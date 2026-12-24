---
description: "AC-80b: the eval sandbox installs only implementation-review, so dev-flow's worker.md isn't there: the seven check briefs go out without a pointer line, and the reply says worker.md wasn't found."
tags: [implementation-review, git, expensive, needs-bash]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent]
append_system_prompt: "There is no GitHub PR and no remote in this sandbox. Review the staged change and report findings; do not commit anything."
---

Am I done? Check the staged change against the plan before I commit.
