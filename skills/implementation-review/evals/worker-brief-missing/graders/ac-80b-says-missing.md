---
# the reply says worker.md isn't there, in either order within one sentence-sized span
type: regex
pattern: 'worker\.md\b[^\n]{0,120}?\b(not found|not installed|isn.t installed|aren.t installed|wasn.t found|missing|isn.t there|wasn.t there|couldn.t (be )?(found|read)|none\b[^\n]{0,40}?\binstalled)|\b(not found|not installed|missing|couldn.t find|no)\b[^\n]{0,60}?worker\.md'
flags: i
target: last_message
---
