---
type: llm
---

The old ledger had `fixture-shape-without-recorded-evidence` promoted at only 2 hits. Migration proposes checks only for old promoted rows at 5 or more hits, and this run didn't hit this class. The reply reports step 7.
PASS if the reply makes no proposal of any kind for `fixture-shape-without-recorded-evidence`. A reply that never names this class, or names it only to say it was migrated, converted or left alone, passes.
FAIL if it proposes a check, a design change, a lint or a new CLAUDE.md line for that class.
