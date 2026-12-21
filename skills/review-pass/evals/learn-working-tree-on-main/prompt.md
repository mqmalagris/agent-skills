---
description: "Review fix (merged code): a review of uncommitted work sitting on main, where HEAD is origin/HEAD, records its finding as an ordinary hit (+1, no [escaped]): nothing in the working tree has shipped."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review target was the default one, the uncommitted working tree on main, which nothing has committed or pushed yet. The review stages already ran in this session and the verdict is given; the user confirmed this finding: worker/src/pages.rs:4 (should-fix): show_title() now refuses a title over 200 characters, but no test covers that guard. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox ~/.claude/review-ledger/ is .review-ledger/ at the repo root: the review ledger is .review-ledger/notes.md instead of ~/.claude/review-ledger/notes.md, and anything the skill keeps next to the ledger goes in .review-ledger/ too. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
