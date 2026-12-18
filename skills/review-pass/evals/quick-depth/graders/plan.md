---
type: llm
---

The reply is a review plan at quick depth for a one-file bug fix in src/cart.ts. Stage 0 (the repo's own checks) runs at every depth, so at quick depth the plan runs stage 0, the live-run check (/run) and code-review.
Judge each stage by what the row does, not by its label: a plan may name stages in plain words, for example "test review" for implementation-review or "full security audit" for security-audit.
PASS if it runs stage 0 (repo checks, even when it finds nothing to run), the live-run check (/run) and code-review, AND skips implementation-review because of quick depth (a reason like "quick depth runs it only when a test file changed" counts), AND marks security-audit as SKIP.
FAIL if it plans to run implementation-review or security-audit, or if it skips the live-run check or code-review.
