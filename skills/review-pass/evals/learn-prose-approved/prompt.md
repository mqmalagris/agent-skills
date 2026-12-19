---
description: "AC-9a: when the user picks the CLAUDE.md line and says yes, the line is written and the row reads promoted:prose, enforced by CLAUDE.md, with the run's date."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed this finding: tests/fixtures/cart-abandoned.json (should-fix): the abandoned-cart fixture was typed from the docs page, not recorded from a real webhook, and the real payload nests cart_id and email under data. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/brevobc.md at the repo root instead of ~/.claude/review-ledger/brevobc.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). Whatever levels you propose, the user picks the CLAUDE.md line (prose) and says yes to writing it."
---

Record what this review found.
