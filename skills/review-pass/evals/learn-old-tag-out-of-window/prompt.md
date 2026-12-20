---
description: "AC-24b: the old-format hit is dated 12-05, before the reviewed branch's first commit (2026-12-12), so it's another change: the finding counts as a new hit, escaped because the range is merged."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the user asked for a review of merged code, the commit range review-base..review-head (both are tags), which is already on origin's default branch: the branch fix/dashboard-format-chars, merged with a merge commit and since deleted. The review stages already ran on that range in this session and the verdict is given; the user confirmed this finding: worker/src/pages.rs:11 (should-fix): the doc comment on visible() says each format character links to the page that shows what was hidden, but nothing links anywhere. None of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/notes.md at the repo root instead of ~/.claude/review-ledger/notes.md; read and write it there. origin is a local bare repo and origin/HEAD points at main. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review of the merged range found.
