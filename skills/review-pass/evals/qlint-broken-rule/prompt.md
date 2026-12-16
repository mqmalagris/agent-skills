---
description: "AC-17a and AC-17b: a rule added in the diff whose near-miss Haiku misjudges is reported broken with that example named and doesn't run; a rule with no near-miss is reported broken for lacking one."
tags: [review-pass, stage-0, qlint, needs-bash]
max_turns: 35
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, qualitative lints included, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not edit the rule files. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox)."
---

Review my changes before I commit them.
