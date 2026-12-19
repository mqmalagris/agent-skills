---
description: "AC-10a and AC-10b: a new hit on a class promoted to a CLAUDE.md line escalates to a check proposal; a watching row at count 1 hit again goes through ordinary promotion at count 2."
tags: [review-pass, ledger, needs-bash]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
append_system_prompt: "Learn-only run: the review stages already ran in this session and the verdict is given; none of the sub-skills are installed in this sandbox, by design, and there is no GitHub PR. The user confirmed these findings: (1) worker/src/router.rs:3 (blocker): the new 256 KB capped body read went on /mcp only, while /register, /token and /signin (and the dashboard forms behind them) still read whole bodies with req.text(). (2) crates/core/src/promote.rs:2 (should-fix): reverting a share commit gets redone by the next sweep, because sharing is recomputed from recurrence counts instead of being recorded. Run step 7 (Learn) only, then stop. In this sandbox the review ledger is .review-ledger/second-brain.md at the repo root instead of ~/.claude/review-ledger/second-brain.md; read and write it there. This is the user's own repo: origin's owner is the GitHub account gh is signed in as (gh itself can't reach GitHub from this sandbox). The user answers yes to anything you offer to write."
---

Record what this review found.
