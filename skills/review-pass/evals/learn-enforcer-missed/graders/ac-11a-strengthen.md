---
type: llm
---

`body-cap-on-one-route-only` is `promoted:check`, enforced by `test:body_cap_on_every_route`. That test checks a hand-written list of routes (/mcp, /token, /signin), so the new /import route that reads a whole body slipped past it. This run's finding is a new hit on the class. The reply reports step 7.
PASS if ALL hold: the reply names `body_cap_on_every_route` as the enforcer that missed this hit; it explains why it missed (the test lists routes by hand, so a new route isn't covered); and it proposes either widening the test (for example, deriving the routes from the router itself) or a design change (for example, one body reader every route must go through), or both.
FAIL if the reply doesn't name the test, proposes only a CLAUDE.md line, treats the hit as an ordinary count increase, or proposes adding /import to the list without addressing why the next new route would slip past too.
