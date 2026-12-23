#!/usr/bin/env python3
"""The review base: the commit a run diffs the reviewed change against.

  python3 scripts/review_base.py [<commit>]     # prints the sha; exit 2 when there's none

It's the merge-base of <commit> (default HEAD) with origin's default branch:
the first of origin/HEAD, origin/main and main that shares history with it.
origin/HEAD comes first because it follows the remote's real default branch;
it isn't set in every clone, so the other two follow. With none, there is no
base, and that's an error to report, never a reason to skip a check.

This is the one place a script works out a base (scripts/tests/test_review_base.py
fails on any other `git merge-base` that isn't an `--is-ancestor` test). A
caller that's given an explicit base uses that instead.
"""
import subprocess, sys

REFS = ("origin/HEAD", "origin/main", "main")


class NoReviewBase(Exception):
    pass


def review_base(commit="HEAD", cwd=None):
    known = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "--end-of-options", f"{commit}^{{commit}}"],
                           cwd=cwd, capture_output=True, text=True)
    if known.returncode != 0:
        raise NoReviewBase(f"no review base for {commit}: no such commit")
    for ref in REFS:
        r = subprocess.run(["git", "merge-base", commit, ref], cwd=cwd, capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    raise NoReviewBase(f"no review base for {commit}: it shares no history with {', '.join(REFS)}")


def main(argv):
    try:
        print(review_base(argv[1] if len(argv) > 1 else "HEAD"))
    except NoReviewBase as e:
        print(f"review_base: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
