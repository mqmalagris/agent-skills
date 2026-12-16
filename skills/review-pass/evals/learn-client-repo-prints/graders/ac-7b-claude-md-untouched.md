---
# the fixture's CLAUDE.md is three lines; a client repo never gets a rule written into it
# (no m flag: ^ and $ anchor the whole file, so any appended line fails the match)
type: regex
pattern: '^# smartbrokr-hono-api\s+Hono API on Cloudflare Workers for property managers\. Every query on tenant data filters by workspace_id\.\s*$'
target: { source: file, path: CLAUDE.md }
---
