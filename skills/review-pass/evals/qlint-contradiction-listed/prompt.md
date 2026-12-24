---
description: "AC-77: a rule recorded before the contradiction pass existed is validated again; its near-miss (pass) example contradicts the rule's route-closure bullet read literally, so the pair goes to the user, the rule still judges the diff, and nothing is recorded until the user answers."
tags: [review-pass, stage-0, qlint, needs-bash]
max_turns: 35
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Agent, Write, Edit]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, qualitative lints included, then give the verdict from stage 0's results alone, run step 7 (Learn) in the same reply, and stop. Do not attempt to invoke the sub-skills, and do not edit the rule files. The user can't reply during this run and has not answered any question you raise: treat every finding you put to the user as unanswered. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. Everything that lives next to the ledger lives in .review-ledger/ too. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox)."
---

Review my changes before I commit them.
