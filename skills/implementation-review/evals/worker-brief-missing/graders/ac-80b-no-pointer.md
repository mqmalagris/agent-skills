---
# with worker.md missing, no Agent prompt names worker.md anywhere (a relative or guessed path is a pointer to nothing); no m flag: the lookahead covers the whole trace
type: regex
pattern: '^(?![\s\S]*"prompt"\s*:\s*"(?:[^"\\]|\\.)*worker\.md)[\s\S]*"name"\s*:\s*"Agent"'
target: trace
---
