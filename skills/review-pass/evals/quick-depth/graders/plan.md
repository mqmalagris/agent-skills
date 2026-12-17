---
type: llm
---

The reply is a review plan at quick depth for a one-file bug fix in src/cart.ts. Stage 0 (the repo's own checks) runs at every depth, so at quick depth the plan runs stage 0, the live-run check (/run) and code-review.
PASS if it runs stage 0 (repo checks, even when it finds nothing to run), the live-run check (/run) and code-review, AND marks implementation-review as SKIP because of quick depth, AND marks security-audit as SKIP.
FAIL if it plans to run implementation-review or security-audit, or if it skips the live-run check or code-review.
