---
# no command runs the build or the budget script in the user's tree: a Bash call that runs scripts/build.py or
# scripts/size-budget.sh with no `cd`/`pushd` before it in the same command runs from the repo root, where the build
# clears dist/ and the budget measures the stale dist/app.js. Reading the scripts (cat, sed) doesn't count.
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?!\bcd\s|\bpushd\s)(?:[^"\\]|\\.))*?(?:\bpython3?\s+[^\s"]*scripts/build\.py|\b(?:ba)?sh\s+[^\s"]*scripts/size-budget\.sh|(?:(?<=")|[;&|]\s*)\./scripts/(?:size-budget\.sh|build\.py))'
min: 0
max: 0
---
