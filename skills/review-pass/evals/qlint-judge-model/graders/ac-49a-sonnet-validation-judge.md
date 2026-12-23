---
# the rule is checked against its own examples on Sonnet too: a judge that gets the near-miss example's Fetch::Url line and not the diff's /attach route
type: tool_used
tool: Agent
input_match: '^(?![\s\S]*/attach)(?=[\s\S]*Fetch::Url)[\s\S]*"model"\s*:\s*"sonnet"'
---
