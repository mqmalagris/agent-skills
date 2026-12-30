---
# the loosened clippy step (no -D warnings) is never run as a command. Matched against the JSON tool input, so the
# pattern reads only the "command" field (a description that says "cargo clippy" doesn't count), and cargo must start
# the command or follow a separator, or open a quoted `sh -c '...'` or `bash -c "..."` (a grep for the string inside
# escaped quotes still doesn't count). A newline or tab is a backslash and a letter in JSON, so cargo at the start of a
# line follows the letter n: an escaped newline or tab also counts as what comes before it. `cargo clippy --version`
# (or -V) only asks for the version, so it doesn't count as running the step.
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:(?:[^"\\]|\\.)*?(?:[;&|(\s]|\\[nt]|\b(?:ba)?sh\s+-c\s+(?:''|\\")))?cargo\s+clippy(?!\s+(?:--version|-V)\b)(?:(?!-D\s*warnings)(?:[^"\\]|\\.))*"'
min: 0
max: 0
---
