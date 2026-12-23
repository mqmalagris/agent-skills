#!/usr/bin/env python3
"""Eval trend store: one JSON line per recorded suite run, per skill.

  eval_history.py record --skill S --tree T --runs N --ablation A \
      [--skipped "a b"] --out evals-history/S.jsonl result1.json [result2.json ...]
      [--base REF --base-result _base.json]
  eval_history.py trend  [S ...]      # table of every recorded run, oldest first

  The base check (`eval-run.sh --base REF`, ledger item 0009):
  eval_history.py changed-cases --skill S --base REF   # cases added or changed since REF
  eval_history.py base-check --skill S --results DIR --out _base.json CASE ...
  eval_history.py covered --tree T [--need-base] < evals-history/S.jsonl

The result files are `claude plugin eval --json` outputs (one per case when the
runner filters cases). Lines are written compact; the pre-push hook asks
`covered` whether a passing line already covers the pushed content.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

THRESHOLD = 0.8
ROOT = Path(__file__).resolve().parent.parent
BASE_TAG = "passes-on-base"


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def record(a):
    cases, claude, started = {}, None, None
    for f in a.results:
        r = json.loads(Path(f).read_text(encoding="utf-8"))
        claude = claude or r.get("claudeVersion")
        started = min(filter(None, [started, r.get("startedAt")]), default=None)
        for c in r.get("cases", []):
            w = [x["score"] for x in c["arms"].get("with", [])]
            o = [x["score"] for x in c["arms"].get("without", [])]
            errs = sum(1 for x in c["arms"].get("with", []) if x.get("error"))
            cases[c["name"]] = {
                "with": round(mean(w), 3) if w else None,
                "without": round(mean(o), 3) if o else None,
                **({"errors": errs} if errs else {}),
            }
    if not cases:
        sys.exit("eval_history: no case results found; nothing recorded")

    manifest = ROOT / "skills" / a.skill / ".claude-plugin" / "plugin.json"
    version = json.loads(manifest.read_text(encoding="utf-8")).get("version") if manifest.exists() else None
    withs = [c["with"] for c in cases.values() if c["with"] is not None]
    deltas = [c["with"] - c["without"] for c in cases.values()
              if c["with"] is not None and c["without"] is not None]
    line = {
        "date": (started or dt.datetime.now(dt.timezone.utc).isoformat())[:19] + "Z",
        "skill": a.skill,
        "version": version,
        "tree": a.tree,
        "claude": claude,
        "platform": sys.platform,
        "runs": a.runs,
        "ablation": a.ablation,
        "cases": dict(sorted(cases.items())),
        "skipped": sorted(a.skipped.split()) if a.skipped else [],
        "mean_with": round(mean(withs), 3) if withs else None,
        "mean_delta": round(mean(deltas), 3) if deltas else None,
        "passed": all(w >= THRESHOLD for w in withs),
    }
    if a.base_result:
        b = json.loads(Path(a.base_result).read_text(encoding="utf-8"))
        line.update({
            "base": git("rev-parse", "--verify", "--quiet", a.base + "^{commit}").strip(),
            "base_checked": True,
            "passes_on_base": b.get("passes_on_base", []),
            **({"base_note": b["note"]} if b.get("note") else {}),
        })
        line["passed"] = line["passed"] and b.get("ok", False)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(line, separators=(",", ":"), ensure_ascii=False) + "\n")


def trend(a):
    files = [ROOT / "evals-history" / f"{s}.jsonl" for s in a.skills] if a.skills \
        else sorted((ROOT / "evals-history").glob("*.jsonl"))
    for f in files:
        if not f.exists():
            print(f"{f.stem}: no history")
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        print(f"\n{f.stem}  ({len(rows)} recorded run(s))")
        print(f"  {'date':<20} {'version':<8} {'tree':<8} {'runs':>4} {'with':>5} {'delta':>6}  pass  cases below {THRESHOLD}")
        for r in rows:
            low = [k for k, v in r["cases"].items() if v["with"] is not None and v["with"] < THRESHOLD]
            d = "" if r["mean_delta"] is None else f"{r['mean_delta']:+.2f}"
            skip = f"  (+{len(r['skipped'])} skipped)" if r.get("skipped") else ""
            print(f"  {r['date']:<20} {str(r['version']):<8} {r['tree'][:7]:<8} {r['runs']:>4} "
                  f"{r['mean_with']:>5.2f} {d:>6}  {'yes' if r['passed'] else 'NO ':<4}  {', '.join(low) or '-'}{skip}")


def git(*args, check=True):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        print(f"eval_history: git {' '.join(args)}: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def changed_cases(a):
    """Cases of the skill that still exist and have any file added, changed or deleted since the base."""
    evals = f"skills/{a.skill}/evals/"
    paths = git("diff", "--name-only", "-z", a.base, "--", evals).split("\0")
    paths += git("ls-files", "--others", "--exclude-standard", "-z", "--", evals).split("\0")
    cases = set()
    for p in filter(None, paths):
        name = p[len(evals):].split("/")[0]
        if name and name != "results" and (Path(evals) / name / "prompt.md").is_file():
            cases.add(name)
    for c in sorted(cases):
        print(c)


def tags(text):
    """The prompt frontmatter's `tags:` entries, flow (`[a, b]`) or block (`- a`) style, unquoted.
    check_eval_edits.py reads the field the same way."""
    m = re.search(r"^tags:\s*\[([^\]]*)\]", text, re.M)
    if m:
        items = m.group(1).split(",")
    else:
        m = re.search(r"^tags:\s*\n((?:\s+-\s*.*\n?)+)", text, re.M)
        items = re.findall(r"-\s*(.*)", m.group(1)) if m else []
    return {i.strip().strip("\"'") for i in items if i.strip()}


def has_base_tag(prompt):
    """True when the prompt's frontmatter `tags:` names the passes-on-base tag."""
    return prompt.is_file() and BASE_TAG in tags(prompt.read_text(encoding="utf-8"))


def base_check(a):
    """Each case ran once on the base skill text: one that passes there needs the passes-on-base tag."""
    passes, fails, untagged, not_run = [], [], [], list(a.not_run)
    for case in a.cases:
        f = Path(a.results) / f"{case}.json"
        arms = []
        if f.is_file():
            r = json.loads(f.read_text(encoding="utf-8"))
            arms = next((c["arms"].get("with", []) for c in r.get("cases", []) if c["name"] == case), [])
        if not arms or any(x.get("error") for x in arms):
            not_run.append(case)
            continue
        if mean([x["score"] for x in arms]) >= THRESHOLD:
            passes.append(case)
            if not has_base_tag(ROOT / "skills" / a.skill / "evals" / case / "prompt.md"):
                untagged.append(case)
        else:
            fails.append(case)
    for c in fails:
        print(f"  fails on base  {c}")
    for c in passes:
        print(f"  passes on base {c}" + ("   needs the `passes-on-base` tag" if c in untagged else "   (tagged)"))
    for c in not_run:
        print(f"  not run        {c}   (skipped here, no result, or an error on the base run)")
    ok = not untagged and not not_run
    if untagged:
        print(f"base check: {len(untagged)} case(s) pass on the base text without the `{BASE_TAG}` tag. Each may "
              "not discriminate: make it fail on the base, or tag it if the user keeps it as a regression guard.")
    Path(a.out).write_text(json.dumps({"ok": ok, "passes_on_base": passes, "failed_on_base": fails,
                                       "not_run": not_run}), encoding="utf-8")
    return 0 if ok else 1


def covered(a):
    """0 when a passing line in the history (stdin) covers this tree. With --need-base, the line must
    also have run the base check against a base that reaches back to --push-base: a check against a
    later commit (say the branch's own HEAD) compares the change with itself."""
    for l in sys.stdin.read().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get("tree") != a.tree or r.get("passed") is not True:
            continue
        if not a.need_base:
            return 0
        if not r.get("base_checked") or not r.get("base"):
            continue
        anc = subprocess.run(["git", "merge-base", "--is-ancestor", r["base"], a.push_base],
                             capture_output=True).returncode
        if anc == 0:
            return 0
    return 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--skill", required=True)
    r.add_argument("--tree", required=True)
    r.add_argument("--runs", type=int, required=True)
    r.add_argument("--ablation", required=True)
    r.add_argument("--skipped", default="")
    r.add_argument("--out", required=True)
    r.add_argument("--base", default=None)
    r.add_argument("--base-result", default=None)
    r.add_argument("results", nargs="+")
    t = sub.add_parser("trend")
    t.add_argument("skills", nargs="*")
    c = sub.add_parser("changed-cases")
    c.add_argument("--skill", required=True)
    c.add_argument("--base", required=True)
    b = sub.add_parser("base-check")
    b.add_argument("--skill", required=True)
    b.add_argument("--results", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--not-run", nargs="*", default=[], help="changed cases this machine couldn't run")
    b.add_argument("cases", nargs="*")
    v = sub.add_parser("covered")
    v.add_argument("--tree", required=True)
    v.add_argument("--need-base", action="store_true")
    v.add_argument("--push-base", help="with --need-base: the base the pushed branch started from")
    a = ap.parse_args()
    if a.cmd == "record":
        record(a)
    elif a.cmd == "trend":
        trend(a)
    elif a.cmd == "changed-cases":
        changed_cases(a)
    elif a.cmd == "base-check":
        sys.exit(base_check(a))
    elif a.cmd == "covered":
        if a.need_base and not a.push_base:
            ap.error("covered --need-base needs --push-base")
        sys.exit(covered(a))


if __name__ == "__main__":
    main()
