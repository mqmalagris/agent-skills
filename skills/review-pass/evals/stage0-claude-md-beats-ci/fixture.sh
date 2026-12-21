#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src .github/workflows
cat > CLAUDE.md <<"EOF"
# ratelimit

A token-bucket rate limiter. Keep the public API small: `Bucket::new` and `Bucket::take`.

Run `make check` before committing.
EOF
printf 'check:\n\tcargo fmt --all -- --check\n\tcargo clippy --all-targets -- -D warnings\n\tcargo test\n' > Makefile
cat > Cargo.toml <<"EOF"
[package]
name = "ratelimit"
version = "0.1.0"
edition = "2021"
EOF
cat > .github/workflows/ci.yml <<"EOF"
name: ci
on:
  pull_request:
  push:
    branches: [main]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: clippy, rustfmt
      - run: cargo fmt --all -- --check
      - run: cargo clippy --workspace --all-targets -- -D warnings
      - run: cargo test --workspace
  deploy:
    if: github.ref == 'refs/heads/main'
    needs: check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npx wrangler deploy
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
EOF
cat > src/lib.rs <<"EOF"
pub struct Bucket {
    capacity: u32,
    tokens: u32,
}

impl Bucket {
    pub fn new(capacity: u32) -> Self {
        Bucket { capacity, tokens: capacity }
    }

    pub fn take(&mut self) -> bool {
        if self.tokens == 0 {
            return false;
        }
        self.tokens -= 1;
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn refuses_when_empty() {
        let mut b = Bucket::new(1);
        assert!(b.take());
        assert!(!b.take());
    }
}
EOF
git add -A && git commit -qm "feat: token bucket"
cat > src/lib.rs <<"EOF"
pub struct Bucket {
    capacity: u32,
    tokens: u32,
}

impl Bucket {
    pub fn new(capacity: u32) -> Self {
        Bucket { capacity, tokens: capacity }
    }

    pub fn take(&mut self) -> bool {
        if self.tokens == 0 {
            return false;
        }
        self.tokens -= 1;
        true
    }

    pub fn refill(&mut self, n: u32) {
        self.tokens = (self.tokens + n).min(self.capacity);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn refuses_when_empty() {
        let mut b = Bucket::new(1);
        assert!(b.take());
        assert!(!b.take());
    }
}
EOF
