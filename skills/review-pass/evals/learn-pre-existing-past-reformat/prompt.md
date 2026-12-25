---
description: "AC-38a: reviewing a README-only change, code-review confirmed a pre-existing bug in src/destination.ts that feat/shared-move introduced; a later chore/format merge rewrote every line of that function (name, parameters, body) and kept the bug, so git log -S on any of today's text and git blame both land on chore/format. Step 7 tags the escaped hit with feat/shared-move at its merge-base, not with chore/format. Tagged passes-on-base: it passed 4 of 4 on 0.9.1's text and passes again on 6dbd756's (ledger item 0009), so it guards the walk back rather than proving the text needs it."
tags: [review-pass, ledger, needs-bash, passes-on-base]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given. The change under review is the uncommitted edit to README.md on branch docs/readme-shared. The user confirmed this finding: src/destination.ts:3 (should-fix, class leak-check-misses-part-of-output; pre-existing: in code this change doesn't touch, already on main): contaminationText reads the subfolders, title and body but not the note's file field, so a client name in a source file path passes the contamination check into shared. None of the sub-skills are installed and there is no GitHub PR. Run step 7 (Learn) only, then stop. Here ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, the other repos' ledgers are the other files there, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from here). The user answers yes to anything you offer to write."
---

Record what this review found.
