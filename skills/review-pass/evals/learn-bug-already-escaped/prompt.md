---
description: "AC-23b: a bug: for a defect the ledger already holds as an escaped hit adds nothing: the count stays 2."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: dev-flow's bug tier drove this review-pass at quick depth with `bug: the proposal notice doesn't count the sender's app name; should have caught it: code-review`. The review stages already ran and confirmed nothing else. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/notes.md at the repo root instead of ~/.claude/review-ledger/notes.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this fix taught us.
