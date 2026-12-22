---
description: "AC-37a: review-pass runs in a linked worktree whose docs/intent tracks 0001-0005, while the main checkout also holds untracked 0006 and 0007. The user's yes files the proposal next to the ledger as notes.intent/0008-*, and neither checkout gains a file."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given. The change under review is the uncommitted edit in the linked worktree .claude/worktrees/fix-notice (branch fix/notice): run every command from that folder. The user confirmed this finding: src/cli/move.ts (should-fix, class guard-on-one-path-only): this change makes src/web/accept.ts warn about hidden characters in a draft's sender and source file before an accept, but src/cli/move.ts still files the same draft without that warning. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the main checkout's root (this sandbox's root folder, not the worktree): the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
