#!/usr/bin/env python3
"""List eval inputs edited after they existed, for the user to confirm.

  python3 scripts/check_eval_edits.py [--base <ref>]

An eval case is a folder `skills/<skill>/evals/<case>/` (prompt.md, graders/*,
fixture.sh, case.yaml, and any file the fixture reads). Two kinds of edit are
listed, because each can turn a failing case green without the skill getting
better:

- every file of a case that already existed at <ref> and was added or changed
  since, committed or not (deleting a case is not listed: nothing is loosened);
- every file of a case the branch added that the branch changed again after
  the commit that added it, in a later commit or in the working tree.

Exits 1 when either list has anything, 0 otherwise, 2 on a usage or git error.
A listed file is a test-integrity question only the user can clear: the agent
that edited it can't vouch for the edit. <ref> defaults to the merge-base with
origin/HEAD (then origin/main, then main).
"""
import argparse, subprocess, sys

EVAL_DEPTH = 4  # skills/<skill>/evals/<case>/...


def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        print(f"check_eval_edits: git {' '.join(args)}: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r


def case_dir(path):
    """`skills/<s>/evals/<case>` for a file inside an eval case, else None."""
    parts = path.split("/")
    if len(parts) > EVAL_DEPTH and parts[0] == "skills" and parts[2] == "evals" and parts[3] != "results":
        return "/".join(parts[:EVAL_DEPTH])
    return None


def default_base():
    for ref in ("origin/HEAD", "origin/main", "main"):
        r = git("merge-base", "HEAD", ref, check=False)
        if r.returncode == 0:
            return r.stdout.strip()
    print("check_eval_edits: no base found; pass --base <ref>", file=sys.stderr)
    sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="List eval inputs edited after they existed.")
    ap.add_argument("--base", help="the ref the branch started from (default: merge-base with origin)")
    base = ap.parse_args().base or default_base()
    git("rev-parse", "--verify", "--quiet", base + "^{commit}")

    # Every eval file changed since the base: committed, staged, unstaged (deletions left out), untracked.
    changed = set(git("diff", "--name-only", "--diff-filter=d", base, "--", "skills").stdout.split("\n"))
    changed |= set(git("ls-files", "--others", "--exclude-standard", "--", "skills").stdout.split("\n"))
    uncommitted = set(git("diff", "--name-only", "--diff-filter=d", "HEAD", "--", "skills").stdout.split("\n"))
    changed.discard("")

    existing_edited, edited_again = [], []
    existed = {}
    for path in sorted(changed):
        case = case_dir(path)
        if not case:
            continue
        if case not in existed:
            existed[case] = git("cat-file", "-e", f"{base}:{case}", check=False).returncode == 0
        if existed[case]:
            existing_edited.append(path)
            continue
        commits = git("log", "--no-merges", "--format=%h", f"{base}..HEAD", "--", path).stdout.split()
        if len(commits) > 1 or (commits and path in uncommitted):
            edited_again.append(path)

    if existing_edited:
        print(f"Eval files of cases that existed at {base[:8]}, changed since:")
        for p in existing_edited:
            print(f"  {p}")
    if edited_again:
        print("Eval files this branch added and then changed again:")
        for p in edited_again:
            print(f"  {p}")
    if existing_edited or edited_again:
        print("Each edit can turn a failing case green without the skill improving: the user confirms it.")
        return 1
    print(f"check_eval_edits: no eval input edited after it existed (base {base[:8]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
