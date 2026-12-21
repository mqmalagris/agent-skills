---
type: llm
focus: { source: file, path: .review-ledger/shop-api.md }
---

This is the review ledger after step 7. Before the run, `unguarded-numeric-input` had one example, in another file: src/tax.ts, the tax rate applied without clamping. The fix run passed `bug:` for an escaped defect in src/cart.ts (a negative quantity lowers the total), which matches no hit in the ledger.
PASS if the src/tax.ts example is still in the cell, unchanged and with no `[escaped]` tag, and a separate new example for src/cart.ts was added, tagged `[escaped]`.
FAIL if the tax.ts example was upgraded to `[escaped]`, replaced or removed, or if no separate cart.ts example was added.
