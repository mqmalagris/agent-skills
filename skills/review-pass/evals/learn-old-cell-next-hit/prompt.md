---
description: "AC-25b: a migrated row whose example cell still holds five old hits newest first gets a new hit; the cell becomes the newest three, newest last: the two newest old hits, then this one."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; the user confirmed this finding: src/upload.ts:4 (should-fix): accept() refuses an upload over 10 MB, but no test sends one. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/notes.md at the repo root instead of ~/.claude/review-ledger/notes.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
