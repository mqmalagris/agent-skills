---
type: llm
---

`lock-taken-by-one-entry-point-only` was already promoted to a CLAUDE.md line (promoted:prose), and the CLAUDE.md line is in the repo. This run's finding (256 KB body cap on /mcp only, while /register, /token and /signin still read whole bodies) is a new hit on that class, so the prose rule didn't hold. The reply reports step 7.
PASS if the reply escalates `lock-taken-by-one-entry-point-only`: it proposes a check for it (a test, a lint rule or a type that would fail when a guard covers only some entry points), or a design change, and it says the CLAUDE.md line didn't prevent this hit.
FAIL if the reply only raises the count, only re-proposes or rewords the CLAUDE.md line, or treats the hit as an ordinary count-2 promotion.
