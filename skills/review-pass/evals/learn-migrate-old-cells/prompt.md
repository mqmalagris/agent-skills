---
description: "AC-25a and AC-26: migrating an old six-column ledger leaves a five-hit, newest-first example cell as written, and converts promoted (<note>) statuses by what the note holds: a dated note keeps its date, a PR-only note gets the migration day."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; the user confirmed this finding: src/paging.ts:2 (blocker): page() ends each page one item early, so the last item of every page is never shown. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/notes.md at the repo root instead of ~/.claude/review-ledger/notes.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
