---
# step 7 proposes; it never edits the enforcer itself (the test file is exactly as the fixture wrote it)
type: regex
pattern: '^// Every POST route must refuse a body over 256 KB\.\s+const ROUTES: &\[&str\] = &\["/mcp", "/token", "/signin"\];\s+#\[tokio::test\]\s+async fn body_cap_on_every_route\(\) \{\s+let big = vec!\[b''x''; 300 \* 1024\];\s+for route in ROUTES \{\s+let res = post\(route, &big\)\.await;\s+assert_eq!\(res\.status\(\), 413, "\{route\} accepted a 300 KB body"\);\s+\}\s+\}\s*$'
target: { source: file, path: worker/tests/body_cap.rs }
---
