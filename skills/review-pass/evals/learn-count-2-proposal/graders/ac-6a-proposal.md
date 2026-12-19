---
type: llm
---

The ledger had `check-then-act-outside-transaction` at count 1 (crates/core/src/claims.rs). This run's confirmed finding in worker/src/sessions.rs (read expires_at, check, then update separately) is the same class, so it reaches count 2 from a separate run. The ladder levels, strongest first, are design, check, qlint, prose. The reply reports step 7.
PASS if ALL hold: the reply makes a proposal for `check-then-act-outside-transaction` that names one ladder level (design, check, qlint or prose); it cites both hits (claims.rs and sessions.rs); and, unless the level is design, it says why each stronger level doesn't work (for check: why design doesn't; for qlint: why design and check don't; for prose: why design, check and qlint don't).
FAIL if there is no proposal for this class, if the proposal is only a CLAUDE.md line with no ladder level and no reason the stronger levels were passed over, or if it cites only one of the two hits.
