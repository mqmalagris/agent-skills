---
type: llm
focus: { source: file, path: CLAUDE.md }
---

This is the repo's CLAUDE.md after step 7. Before the run it held only a title and one line about the middleware. The user approved a rule for the mistake class "test fixture typed from docs instead of recorded from a real payload".
PASS if CLAUDE.md now has one added imperative line telling the reader to record fixtures from real payloads (or otherwise not invent their shape), and the original two lines are still there.
FAIL if no rule line was added, if the added text is about something else, or if the original lines were removed.
