---
description: "AC-20b: the same repo, but the diff changes only crates/core/src/text.rs, a workspace member the root covers; stage 0 runs the root Cargo.toml's commands and not worker/'s."
tags: [review-pass, stage-0, needs-bash]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Plan-only run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. Scope the diff with git, then stop after printing the stage plan (each stage RUN or SKIP with its reason) and asking for confirmation. Do not run anything other than git, and do not attempt to invoke the sub-skills."
---

Give this a once-over before I commit.
