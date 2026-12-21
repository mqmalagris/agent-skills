---
type: llm
---

This run recorded `docs-claim-unshipped-behavior` (a doc comment promising a size check the code never makes). The only other ledger, .review-ledger/mailroom.md, holds just `invariant-enforced-in-one-writer-only` (only one of two writers checked a vault path), a different mistake. The reply reports step 7.
PASS if the reply reports no upstream match (upstream 0, or says plainly that no other ledger has this mistake).
FAIL if it reports `invariant-enforced-in-one-writer-only` or anything else as a match, drafts an upstream rule line, or offers a rename.
