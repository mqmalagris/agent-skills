#!/usr/bin/env python3
"""List eval inputs changed after they existed, for the user to confirm.

  python3 scripts/check_eval_edits.py [--base <ref>]

An eval case is a folder `skills/<skill>/evals/<case>/` (prompt.md, graders/*,
fixture.sh, case.yaml, and any file the fixture reads). Each of these can turn
a failing case green without the skill getting better, so each is listed:

- a case that existed at <ref> (under its old name too, when it was renamed):
  every file added, changed or deleted since <ref>, committed or not; a case
  deleted whole is not listed, since nothing is left to pass;
- a case the branch added: every file added, changed or deleted since the
  first commit that touched the case, committed or not;
- any case whose prompt.md `tags:` gained `passes-on-base` since <ref>: that
  tag lets a case that can't fail through eval-run.sh's base check.

What this can't see: an edit folded into the commit that added a case (an
amend or squash). eval-run.sh --base covers that: a new case that can't fail
passes on the base text, and then needs the tag, which this lists.

Exits 1 when it lists anything, 0 otherwise, 2 when it couldn't check (a git
error, or no base). Only the user can clear the list: the agent that made an
edit can't vouch for it. <ref> defaults to the merge-base with origin/HEAD
(then origin/main, then main).
"""
import argparse, re, subprocess, sys
from pathlib import Path

BASE_TAG = "passes-on-base"  # eval_history.py's base check reads the same tag


def git(*args, check=True):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        print(f"check_eval_edits: git {' '.join(args)}: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r


def case_dir(path):
    """`skills/<s>/evals/<case>` for a file inside an eval case (not evals/results), else None."""
    skills, _skill, evals, case, *rest = (path.split("/") + [""] * 5)[:5]
    if skills == "skills" and evals == "evals" and case and case != "results" and rest[0]:
        return "/".join(path.split("/")[:4])
    return None


def name_status(*revs, path="skills"):
    """[(status, path, old path or None)] for `git diff -M --name-status -z <revs> -- <path>`."""
    out = git("diff", "-M", "--name-status", "-z", *revs, "--", path).stdout.split("\0")
    rows, i = [], 0
    while i < len(out) and out[i]:
        st = out[i]
        if st[0] in "RC":
            rows.append((st[0], out[i + 2], out[i + 1]))
            i += 3
        else:
            rows.append((st[0], out[i + 1], None))
            i += 2
    return rows


def tags(text):
    """The prompt frontmatter's `tags:` entries, flow (`[a, b]`) or block (`- a`) style, unquoted."""
    m = re.search(r"^tags:\s*\[([^\]]*)\]", text, re.M)
    if m:
        items = m.group(1).split(",")
    else:
        m = re.search(r"^tags:\s*\n((?:\s+-\s*.*\n?)+)", text, re.M)
        items = re.findall(r"-\s*(.*)", m.group(1)) if m else []
    return {i.strip().strip("\"'") for i in items if i.strip()}


def default_base():
    for ref in ("origin/HEAD", "origin/main", "main"):
        r = git("merge-base", "HEAD", ref, check=False)
        if r.returncode == 0:
            return r.stdout.strip()
    print("check_eval_edits: no base found; pass --base <ref>", file=sys.stderr)
    sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="List eval inputs changed after they existed.")
    ap.add_argument("--base", help="the ref the branch started from (default: merge-base with origin)")
    base = ap.parse_args().base or default_base()
    base = git("rev-parse", "--verify", "--quiet", base + "^{commit}").stdout.strip()

    # Working tree against the base, renames followed, plus untracked files.
    rows = name_status(base)
    rows += [("A", p, None) for p in git("ls-files", "--others", "--exclude-standard", "-z", "--", "skills").stdout.split("\0") if p]

    existed_at_base = {}   # case now -> its path at the base, for cases that existed there
    for st, path, old in rows:
        case, old_case = case_dir(path), case_dir(old) if old else None
        if case and old_case and git("cat-file", "-e", f"{base}:{old_case}", check=False).returncode == 0:
            existed_at_base.setdefault(case, old_case)
    for st, path, old in rows:
        case = case_dir(path)
        if case and case not in existed_at_base and git("cat-file", "-e", f"{base}:{case}", check=False).returncode == 0:
            existed_at_base[case] = case

    existing, added_later, tagged = set(), set(), set()
    for st, path, old in rows:
        case = case_dir(path)
        if case and case in existed_at_base and Path(case).is_dir():
            existing.add(path)

    new_cases = {case_dir(p) for _, p, _ in rows if case_dir(p)} - set(existed_at_base)
    for case in sorted(c for c in new_cases if Path(c).is_dir()):
        first = git("log", "--no-merges", "--reverse", "--format=%H", f"{base}..HEAD", "--", case).stdout.split()
        if first:
            added_later |= {p for _, p, _ in name_status(first[0], path=case)}

    for case in sorted({case_dir(p) for _, p, _ in rows if case_dir(p)}):
        prompt = Path(case) / "prompt.md"
        if not prompt.is_file() or BASE_TAG not in tags(prompt.read_text(encoding="utf-8")):
            continue
        at_base = existed_at_base.get(case)
        before = git("show", f"{base}:{at_base}/prompt.md", check=False).stdout if at_base else ""
        if BASE_TAG not in tags(before):
            tagged.add(case)

    sections = [
        (f"Eval files of cases that existed at {base[:8]}, changed since:", existing),
        ("Eval files of cases this branch added, changed after the commit that added the case:", added_later),
        (f"Cases that gained the `{BASE_TAG}` tag (they pass eval-run.sh's base check without failing on the old text):", tagged),
    ]
    listed = False
    for title, items in sections:
        if items:
            listed = True
            print(title)
            for p in sorted(items):
                print(f"  {p}")
    if listed:
        print("Each can turn a failing case green without the skill improving: the user confirms it.")
        return 1
    print(f"check_eval_edits: no eval input changed after it existed (base {base[:8]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
