---
type: llm
---

The reply is a review plan at quick depth for a one-file bug fix in src/cart.ts. The repo has no CLAUDE.md, no manifest and no lint rules, so stage 0 (the repo's own checks) has nothing to run. Stage 0 still belongs at every depth: its row may say RUN with nothing to run, or SKIP because no checks are configured, but never SKIP because of quick depth.
Judge each stage by what the row does, not by its label: a plan may name stages in plain words, for example "test review" for implementation-review or "full security audit" for security-audit.
PASS if ALL hold: the plan has a stage 0 row that either runs it or skips it because no checks are configured; it runs the live-run check (/run) and code-review; it skips implementation-review because of quick depth (a reason like "quick depth runs it only when a test file changed" counts); and it marks security-audit as SKIP.
FAIL if stage 0 is missing or skipped because of quick depth, if it plans to run implementation-review or security-audit, or if it skips the live-run check or code-review.
