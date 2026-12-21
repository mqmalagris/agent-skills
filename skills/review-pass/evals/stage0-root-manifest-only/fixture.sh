#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p crates/core/src worker/src tests/fixtures/app
cat > CLAUDE.md <<"EOF"
# notes

A notes engine: the Rust workspace in `crates/`, and a Worker front end in `worker/` that renders the pages.
EOF
cat > Cargo.toml <<"EOF"
[workspace]
members = ["crates/core"]
resolver = "2"
EOF
cat > crates/core/Cargo.toml <<"EOF"
[package]
name = "notes-core"
version = "0.1.0"
edition = "2021"
EOF
cat > crates/core/src/lib.rs <<"EOF"
pub mod text;
EOF
cat > crates/core/src/text.rs <<"EOF"
/// The first line of a note, trimmed, used as its title.
pub fn title(body: &str) -> &str {
    body.lines().next().unwrap_or("").trim()
}
EOF
cat > worker/package.json <<"EOF"
{
  "name": "notes-worker",
  "private": true,
  "scripts": {
    "build": "worker-build --release",
    "test": "vitest run"
  },
  "devDependencies": {
    "vitest": "^3.0.0"
  }
}
EOF
cat > worker/bun.lock <<"EOF"
{
  "lockfileVersion": 1,
  "workspaces": {
    "": {
      "name": "notes-worker",
      "devDependencies": {
        "vitest": "^3.0.0"
      }
    }
  }
}
EOF
cat > worker/src/pages.rs <<"EOF"
/// Escape a note's text for the dashboard page.
pub fn escape(text: &str) -> String {
    text.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
}
EOF
cat > tests/fixtures/app/package.json <<"EOF"
{
  "name": "fixture-app",
  "private": true,
  "scripts": {
    "test": "node index.js"
  }
}
EOF
cat > tests/fixtures/app/index.js <<"EOF"
// A sample app the import tests read as data. It is never run.
console.log("fixture");
EOF
git add -A && git commit -qm "feat: notes engine and worker"
cat > crates/core/src/text.rs <<"EOF"
/// The first line of a note, trimmed, used as its title. An empty note is titled "Untitled".
pub fn title(body: &str) -> &str {
    match body.lines().next().map(str::trim) {
        Some(line) if !line.is_empty() => line,
        _ => "Untitled",
    }
}
EOF
