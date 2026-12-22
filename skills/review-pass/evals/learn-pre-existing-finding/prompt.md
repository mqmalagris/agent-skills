---
description: "AC-36a and AC-36b: reviewing a README-only change, code-review confirmed a bug in src/destination.ts, code the diff never touched, merged to main by feat/shared-move. Step 7 records it as escaped (+2) tagged with feat/shared-move and its merge-base, and records neither the unconfirmed lead nor the nit."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given. The change under review is the uncommitted edit to README.md on branch docs/readme-shared. The user confirmed this finding: src/destination.ts:3 (should-fix, class leak-check-misses-part-of-output; pre-existing: in code this change doesn't touch, already on main): checkedText reads the subfolders, title and body but not the note's file field, so a client name in a source file path passes the contamination check into shared. The review also reported two things the user did not confirm: a lead that an app could sign in under the name hook and pass for a local source (not traced end to end), and a nit that a helper in src/pages.ts is named characters. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
