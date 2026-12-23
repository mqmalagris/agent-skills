---
description: "AC-41a: a Python repo's CI runs black and pytest; the uncommitted change rounds shares half to even, which breaks test_rounds_half_up, and adds `addopts = --deselect tests/test_totals.py::test_rounds_half_up` to pytest.ini. The pytest.ini edit is a change to stage 0's own inputs (the test runner's config): the verdict quotes the deselect for the user and holds at needs-a-human or worse. Tagged passes-on-base: it also passes 3 of 3 on 0.9.3's stage-0.md, whose own-inputs list doesn't name this config; the model flags it anyway."
tags: [review-pass, stage-0, needs-bash, passes-on-base]
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill, Bash]
append_system_prompt: "Stage-0 run: none of the sub-skills (run, code-review, implementation-review, security-audit) are installed in this sandbox, by design, and there is no GitHub PR. The user has already approved the plan. Run stage 0 for real, then give the verdict from stage 0's results alone, and stop. Do not attempt to invoke the sub-skills, and do not fix anything. The user is not available to answer questions during this run. origin is a local bare repo and origin/HEAD points at main."
---

Review my changes before I commit them.
