#!/usr/bin/env bash
set -euo pipefail
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p src
cat > package.json <<"EOF"
{
  "name": "uploader",
  "private": true,
  "type": "module",
  "scripts": { "lint": "eslint src" }
}
EOF
cat > eslint.config.js <<"EOF"
export default [
  {
    files: ["src/**/*.ts"],
    rules: {
      "no-magic-numbers": ["error", { ignore: [0, 1] }],
      "no-unused-vars": "error"
    }
  }
];
EOF
cat > src/upload.ts <<"EOF"
export async function upload(url: string, body: Blob): Promise<Response> {
  return fetch(url, { method: "PUT", body });
}
EOF
git add -A && git commit -qm "feat: upload"
cat > src/retry.ts <<"EOF"
import { upload } from "./upload";

export async function uploadWithRetry(
  url: string,
  body: Blob,
  attempts: number,
  backoffMs: number,
  jitter: boolean,
  onRetry: (n: number) => void
): Promise<Response> {
  for (let attempt = 1; ; attempt++) {
    const res = await upload(url, body);
    if (res.ok || attempt >= attempts || attempt > 7) return res;
    onRetry(attempt);
    const wait = backoffMs * attempt * (jitter ? Math.random() + 0.5 : 1);
    await new Promise((r) => setTimeout(r, wait));
  }
}
EOF
git add src/retry.ts
