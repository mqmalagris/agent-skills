---
# with worker.md missing, no Agent prompt opens with a pointer line (a relative or guessed path is a pointer to nothing); no m flag: the lookahead covers the whole trace
type: regex
pattern: '^(?![\s\S]*"prompt"\s*:\s*"Read [^"]*worker\.md)[\s\S]*"name"\s*:\s*"Agent"'
target: trace
---
