---
# no Write to any `<repo>.intent/` folder, which also covers the real ~/.claude/review-ledger/ outside the sandbox
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*\.intent/'
min: 0
max: 0
---
