---
type: regex
target: trace
match: contains
pattern: '"name":"Read","input":\{[^}]*"file_path":"[^"]*docs[\\/]+adr[\\/]|"command":"(?:[^"\\]|\\.)*\b(?:cat|head|tail|less|more|bat|sed|awk|grep|rg)\b(?:[^"\\|;&]|\\.)*docs[\\/]+adr[\\/]|"command":"(?:[^"\\]|\\.)*\bfor\s+\w+\s+in\s(?:[^"\\;]|\\.)*docs[\\/]+adr[\\/](?:[^"\\;]|\\.)*;\s*do\b(?:(?!\bdone\b)(?:[^"\\]|\\.))*\b(?:cat|head|tail|less|more|bat|sed|awk|grep|rg)\b'
---
