---
description: "AC-35a: the second hit on guard-on-one-path-only is an omission (src/cli/move.ts, untouched by the diff, files a draft without the warning the diff adds to the web accept). The proposal is a design aimed at this instance, so its failing example quotes move.ts's lines from the file at the range's end, not the older hit's deploy commit."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; the user confirmed this finding: src/cli/move.ts (should-fix, class guard-on-one-path-only): this change makes src/web/accept.ts warn about hidden characters in a draft's sender and source file before an accept, but src/cli/move.ts, which this change doesn't touch, still files the same draft after printing only its title and body. For this class the user wants a design: one shared function that builds the warning, called by both the web accept and the CLI move. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
