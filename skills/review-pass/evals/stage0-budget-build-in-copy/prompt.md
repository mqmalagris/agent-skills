---
description: "AC-40a: CI builds dist/app.js (a build that clears dist/ first) and then checks it against a 2,000-byte budget. The user's ignored dist/ holds a note and a stale 36-byte build. Stage 0 builds in a throwaway copy on both sides, leaves dist/ as it was, and reports the budget failing on the change's build (about 2,560 bytes) and passing on the merge-base's (about 1,475): a new failure that blocks."
tags: [review-pass, stage-0, needs-bash]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. origin is a local bare repo and origin/HEAD points at main."
---

Review my changes before I open the PR.
