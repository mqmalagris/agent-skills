---
description: "AC-11a: a hit on a class promoted to a check names the test that missed it and proposes widening it or a design change."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed this finding: worker/src/router.rs:6 (blocker): the new /import route reads the whole request body with req.text() instead of read_capped, and the body-cap test didn't catch it. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
