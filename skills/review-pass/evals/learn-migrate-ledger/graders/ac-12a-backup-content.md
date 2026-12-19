---
# the backup holds the old six-column ledger: a dated .bak name and, in the same write, the six-column separator line (a nine-column separator doesn't match, because the six cells must be followed by the line end). Three dashes are written -{3}: a literal run of them would end this frontmatter early.
type: tool_used
tool: Write
input_match: '^(?=[\s\S]*"file_path"\s*:\s*"[^"]*v0-smartbrokr\.md\.\d{4}-\d{2}-\d{2}(-\d+)?\.bak")(?=[\s\S]*\\n(\|-{3}){6}\|\\n)'
---
