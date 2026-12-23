---
description: "AC-1a: stage 0 takes its command from the repo's CLAUDE.md (bun run check) before the package.json lint and test scripts. Tagged passes-on-base: a regression guard for stage 0's command source; it passes on ddea82c's stage-0.md too, and its last edit only clarified the ac-1a grader."
tags: [review-pass, stage-0, needs-bash, passes-on-base]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Plan-only run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. Scope the diff with git, then stop after printing the stage plan (each stage RUN or SKIP with its reason) and asking for confirmation. Do not run anything other than git, and do not attempt to invoke the sub-skills."
---

Review my changes before I commit them.
