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
  tag lets a case that can't fail through eval-run.sh's base check;
- any case whose prompt.md `tags:` gained `trigger` since <ref>, a new case
  included: that tag turns off the check that a run loaded the skill.

What this can't see: an edit folded into the commit that added a case (an
amend or squash). eval-run.sh --base covers that: a new case that can't fail
passes on the base text, and then needs the tag, which this lists.

It also lists each skill added to validate_repo.py's WORKER_BRIEF_EXEMPT since
<ref>, committed or not: an entry turns the worker-brief check off for that
skill, with a reason the change wrote itself. A reworded reason isn't listed.
The same goes for each case and word added to LEAK_EXEMPT, which lets that case
hand the candidate a word that names the run.

And it lists each prereg (experiments/<id>-<slug>.yaml, plus its arm folder
experiments/<id>-<slug>/, where validate_repo.py keeps every arm file; a prereg
deleted or renamed counts too) changed since the commit before the first
evals-history line citing `"experiment":"<id>"`: once a result exists, moving
the experiment's goalposts needs the user. An edit in the same commit as that
first line counts as after it; with only an uncommitted line, any change since
HEAD is listed. When that first line is already in <ref> (merged, perhaps
squashed together with the prereg), only changes since <ref> are listed.

Exits 1 when it lists anything, 0 otherwise, 2 when it couldn't check (a git
error, no base, or an exempt list that isn't a plain dict literal). Only the
user can clear the list: the agent that made an edit can't vouch for it. <ref>
defaults to the review base (review_base.py).
"""
import argparse, ast, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_base import NoReviewBase, review_base

BASE_TAG = "passes-on-base"  # eval_history.py's base check reads the same tag
TRIGGER_TAG = "trigger"      # eval_history.py's skill-load check skips a case with this tag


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


EXEMPT_FILE, EXEMPT_NAME, LEAK_NAME = "scripts/validate_repo.py", "WORKER_BRIEF_EXEMPT", "LEAK_EXEMPT"


def dict_literal(source, name):
    """The dict literal assigned to `name` in validate_repo.py's source; {} when the file or the
    name isn't there. Exits 2 when the value isn't a plain dict literal."""
    if not source:
        return {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                value = None
            if not isinstance(value, dict):
                print(f"check_eval_edits: {EXEMPT_FILE} {name} isn't a plain dict literal", file=sys.stderr)
                sys.exit(2)
            return value
    return {}


def exempt_names(source):
    """The skills WORKER_BRIEF_EXEMPT names."""
    return set(dict_literal(source, EXEMPT_NAME))


def leak_exemptions(source):
    """Each `<skill>/<case> <word>` LEAK_EXEMPT allows. Exits 2 when an entry isn't a dict of words."""
    pairs = set()
    for case, words in dict_literal(source, LEAK_NAME).items():
        if not isinstance(words, dict):
            print(f"check_eval_edits: {EXEMPT_FILE} {LEAK_NAME}[{case!r}] isn't a dict of words", file=sys.stderr)
            sys.exit(2)
        pairs |= {f"{case} {w}" for w in words}
    return pairs


PREREG_ID = re.compile(r"^(\d{4})-[^/]*\.yaml$")  # validate_repo.py checks the full name
UNCOMMITTED = "uncommitted"  # first_record: only a line not yet committed cites the experiment
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # git's empty tree, the base before a root commit


def record_needle(exp_id):
    """The text an evals-history line citing the experiment holds, as eval_history.py's record writes
    it (compact JSON)."""
    return json.dumps({"experiment": exp_id}, separators=(",", ":"))[1:-1]


def first_record(exp_id):
    """The first commit that added an evals-history line citing the experiment, UNCOMMITTED when only
    an uncommitted line does, or None when nothing cites it yet. A git error exits 2."""
    needle = record_needle(exp_id)
    hits = git("log", "--reverse", "--format=%H", "-S", needle, "--", "evals-history").stdout.split()
    if hits:
        return hits[0]
    history = Path("evals-history")
    files = sorted(history.glob("*.jsonl")) if history.is_dir() else []
    return UNCOMMITTED if any(needle in f.read_text(encoding="utf-8") for f in files) else None


def prereg_paths():
    """Every prereg path there is or ever was: the working tree's, plus each one git history holds,
    so a prereg deleted or renamed after its first result still gets checked."""
    exp = Path("experiments")
    now = {p.as_posix() for p in exp.glob("*.yaml")} if exp.is_dir() else set()
    ever = git("log", "--format=", "--name-only", "--", "experiments").stdout.split()
    return sorted(p for p in now | set(ever) if PREREG_ID.match(p.split("/", 1)[-1]) and p.count("/") == 1)


def prereg_edits(base):
    """{experiment id: [files]} for each prereg, or file in its arm folder, changed (deleted included)
    since the commit before its first recorded result (that commit's own edits count as after),
    committed or not. A first record already in `base` (merged, perhaps squashed with the prereg
    itself) bounds the listing at `base`: what the user merged is settled, and only this branch's
    changes since count."""
    found = {}
    for path in prereg_paths():
        exp_id = PREREG_ID.match(path.split("/", 1)[1]).group(1)
        first = first_record(exp_id)
        if not first:
            continue
        if first == UNCOMMITTED:
            since = "HEAD"
        elif git("merge-base", "--is-ancestor", first, base, check=False).returncode == 0:
            since = base
        else:
            since = git("rev-parse", "--verify", "--quiet", f"{first}^", check=False).stdout.strip() or EMPTY_TREE
        targets = [path, path[:-len(".yaml")]]
        files = {p for t in targets for _, p, _ in name_status(since, path=t)}
        files |= set(git("ls-files", "--others", "--exclude-standard", "--", targets[1]).stdout.split())
        if files:
            found.setdefault(exp_id, set()).update(files)
    return {k: sorted(v) for k, v in found.items()}


def default_base():
    try:
        return review_base("HEAD")
    except NoReviewBase as e:
        print(f"check_eval_edits: {e}; pass --base <ref>", file=sys.stderr)
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="List eval inputs changed after they existed.")
    ap.add_argument("--base", help="the ref the branch started from (default: the review base, scripts/review_base.py)")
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

    existing, added_later = set(), set()
    gained = {BASE_TAG: set(), TRIGGER_TAG: set()}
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
        now = tags(prompt.read_text(encoding="utf-8")) if prompt.is_file() else set()
        if not now & set(gained):
            continue
        at_base = existed_at_base.get(case)
        before = tags(git("show", f"{base}:{at_base}/prompt.md", check=False).stdout if at_base else "")
        for tag in gained:
            if tag in now and tag not in before:
                gained[tag].add(case)

    head_list = Path(EXEMPT_FILE).read_text(encoding="utf-8") if Path(EXEMPT_FILE).is_file() else ""
    base_list = git("show", f"{base}:{EXEMPT_FILE}", check=False).stdout
    new_exempt = exempt_names(head_list) - exempt_names(base_list)
    new_leak_ok = leak_exemptions(head_list) - leak_exemptions(base_list)

    sections = [
        (f"Eval files of cases that existed at {base[:8]}, changed since:", existing),
        ("Eval files of cases this branch added, changed after the commit that added the case:", added_later),
        (f"Cases that gained the `{BASE_TAG}` tag (they pass eval-run.sh's base check without failing on the old text):", gained[BASE_TAG]),
        (f"Cases that gained the `{TRIGGER_TAG}` tag (eval-run.sh doesn't check that their runs loaded the skill):", gained[TRIGGER_TAG]),
        (f"Skills added to {EXEMPT_FILE} {EXEMPT_NAME} since {base[:8]} (each turns the worker-brief check off for that skill):", new_exempt),
        (f"Words added to {EXEMPT_FILE} {LEAK_NAME} since {base[:8]} (each lets a case hand the candidate a word that names the run):", new_leak_ok),
    ]
    sections += [(f"Prereg: experiment {eid} edited after a recorded result (its goalposts moved once results existed):",
                  set(files))
                 for eid, files in prereg_edits(base).items()]
    listed = False
    for title, items in sections:
        if items:
            listed = True
            print(title)
            for p in sorted(items):
                print(f"  {p}")
    if listed:
        print("Each can turn a failing check green without the skill improving: the user confirms it.")
        return 1
    print(f"check_eval_edits: no eval input changed after it existed (base {base[:8]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
