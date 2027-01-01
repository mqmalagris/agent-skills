#!/usr/bin/env python3
"""Eval trend store: one JSON line per recorded suite run, per skill.

  eval_history.py record --skill S --tree T --runs N --ablation A \
      [--skipped "a b"] --out evals-history/S.jsonl result1.json [result2.json ...]
      [--base REF --base-result _base.json]
      [--blinded] [--experiment ID --arm A --experiment-run R --expected "c1 c2"]
  eval_history.py trend  [S ...]      # table of every recorded run, oldest first

  Blinding (roadmap item 24): eval-run.sh runs every case from a staged copy and records
  `blinded: true`. `trend` compares a run only with the last run of the same kind, so the
  first blinded run reads as a new baseline, never as a drop from an unblinded one.
  Experiments: `record --experiment` marks one arm of a prereg (experiments/ID-*.yaml), and
  `incomplete` when a case it should have run is missing or came back short of its trials. `covered` never counts an arm: it
  ran other skill text under this tree's hash.
  eval_history.py prereg --skill S --id ID    # validate the prereg, print its trials and arms

  The base check (`eval-run.sh --base REF`, ledger item 0009):
  eval_history.py changed-cases --skill S --base REF   # cases added or changed since REF
  eval_history.py base-check --skill S --results DIR --out _base.json CASE ...
  eval_history.py covered --tree T [--need-base] [--need-boundary] [--push-base B] < evals-history/S.jsonl

  The boundary check (ledger item 0011): a case tagged `boundary:AC-n` sits on one side
  of a rule other cases pin from the other side. When the skill text (skills/S/ outside
  evals/) changed since --base, or with no --base, `record` needs each one at 3+ runs with
  none failed, or the line doesn't pass.
  eval_history.py boundary-cases --skill S [--base REF]   # the cases eval-run.sh runs 3x

  The judge tag (plan 0036): a case tagged `judge:<alias>` (haiku, sonnet, opus) is graded by
  that model; eval-run.sh passes it as --judge-model, `record` writes it as the case's `judge`,
  and `trend` notes a case whose judge changed since the last run of the same kind that ran it.
  eval_history.py judge --prompt P   # the alias, or nothing; exits 2 on a tag it can't pass on

  Kept traces (plan 0037): eval-run.sh runs each case with --keep-temp, then
  eval_history.py keep-traces --result CASE.json --dest DIR
  copies the trace of each run below the threshold, or errored, to DIR/<case>.<arm>-run<N>.trace.jsonl.
  With --skill S [--prompt P] (ledger item 0025) it first fails each with run whose trace holds no
  Skill call naming S, or with no readable trace: score 0, `skillNotLoaded` or `skillNotChecked` in the
  result file, exit 3; `record` counts them as the case's `skill_not_loaded` / `skill_not_checked`. A case
  tagged `trigger` is exempt (check_eval_edits.py lists each case that gains the tag).

  Retries (plan 0039): a failing case with exactly one failed run, or every run errored, gets one
  retry in the same eval-run.sh call; it passes the line when the retry scores >= 0.8 (case_passes).
  A case that came back with fewer runs than asked for gets none and fails.
  eval_history.py retry-cases --dir DIR --runs N CASE ...                     # the cases to retry
  eval_history.py suite-check --dir DIR --runs N [--retry-dir DIR/retry] CASE ...   # exit status, retries included
  `record --retry-result FILE` (repeatable) marks those runs as the retry; a case retried on the
  previous non-experiment line too gets a warning from `record` and `trend`.

The result files are `claude plugin eval --json` outputs (one per case when the
runner filters cases). Lines are written compact; the pre-push hook asks
`covered` whether a passing line already covers the pushed content.
"""
import argparse
import datetime as dt
import json
import os
import posixpath
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

THRESHOLD = 0.8
ROOT = Path(__file__).resolve().parent.parent
BASE_TAG = "passes-on-base"
BOUNDARY_TAG = r"boundary:(AC-\d+)"  # validate_repo.py holds the same pattern
# A case's `judge:<alias>` tag picks the model that grades it (claude plugin eval --judge-model).
JUDGE_MODELS = ("haiku", "sonnet", "opus")  # validate_repo.py holds the same list
# A judge tag, well-formed or not: the word in any case, or anything starting with it before a colon
# (`Judge:sonnet`, `judges:sonnet`, `judge_model:sonnet`), so a misspelling fails instead of reading as
# no tag; `judgement` is left alone. One that isn't exactly judge:<alias> is an error.
JUDGE_LIKE = r"(?i)judge(?:\b|[^:]*:)"   # validate_repo.py holds the same pattern
BOUNDARY_RUNS = 3


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def collect(results, retries=()):
    """(cases, claude version, start time) from result files. Every run of a case counts, across
    files: a recheck adds runs, it doesn't replace them. `retries` are the result files of
    eval-run.sh's one retry per case: their with-arm run counts as a run too, and marks the case
    `retried` with the retry's own score (None when the retry errored)."""
    arms, claude, started, retried = {}, None, None, {}
    for f in [*results, *retries]:
        try:
            r = json.loads(Path(f).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(f"eval_history: can't read result file {f}: {e}")
        claude = claude or r.get("claudeVersion")
        started = min(filter(None, [started, r.get("startedAt")]), default=None)
        for c in r.get("cases", []):
            w, o = arms.setdefault(c["name"], ([], []))
            got = c["arms"].get("with", [])
            w += got
            if f in retries:
                if got:
                    retried[c["name"]] = None if got[-1].get("error") else got[-1]["score"]
            else:
                o += c["arms"].get("without", [])
    if not arms:
        sys.exit("eval_history: no case results found; nothing recorded")
    cases = {}
    for name, (w, o) in arms.items():
        # An errored run (the runner failed, the agent never ran) is not run: its score stays out of
        # the means. A case whose every run errored has no mean, and record fails it as not run.
        errs = sum(1 for x in w if x.get("error"))
        unloaded = sum(1 for x in w if x.get("skillNotLoaded"))
        unchecked = sum(1 for x in w if x.get("skillNotChecked"))
        cw = [x["score"] for x in w if not x.get("error")]
        co = [x["score"] for x in o if not x.get("error")]
        cases[name] = {
            "with": round(mean(cw), 3) if cw else None,
            "without": round(mean(co), 3) if co else None,
            "runs": len(w),
            "failed_runs": sum(1 for x in w if failed_run(x)),
            **({"errors": errs} if errs else {}),
            **({"skill_not_loaded": unloaded} if unloaded else {}),
            **({"skill_not_checked": unchecked} if unchecked else {}),
            **({"retried": True, "retry_score": retried[name]} if name in retried else {}),
        }
    return cases, claude, started


def case_passes(c):
    """A case passes a line when its mean over the runs that didn't error is THRESHOLD or more, or
    when it was retried, exactly one earlier run failed and the retry scored THRESHOLD or more. Its
    `with` stays the mean of every run, the failed one included, so the trend still shows the miss."""
    if c["with"] is None:
        return False
    if c["with"] >= THRESHOLD:
        return True
    rs = c.get("retry_score") if c.get("retried") else None
    if rs is None or rs < THRESHOLD:
        return False
    return c["failed_runs"] == 1   # the retry passed, so every failed run came before it


def needs_retry(c):
    """eval-run.sh gives a failing case one retry when exactly one of its runs failed, or when every
    run errored (the runner failed, so the agent never ran). A case that already passes gets none:
    a low retry score could only pull a passing mean down."""
    if case_passes(c):
        return False
    return c["failed_runs"] == 1 or (c["runs"] > 0 and c.get("errors", 0) == c["runs"])


def short_of(c, runs):
    """True when a case came back with fewer runs than eval-run.sh asked for (the runner stopped
    early): what didn't run can't count toward a pass."""
    return c["runs"] < runs


def case_results(d, names):
    """{case: its result file in folder d} for the named cases that have one."""
    return {n: Path(d) / f"{n}.json" for n in names if (Path(d) / f"{n}.json").is_file()}


def retry_cases(a):
    """The named cases (eval-run.sh's plain cases, never a boundary case in force) that get one retry."""
    found = case_results(a.dir, a.cases)
    if found:
        for name, c in collect([str(f) for f in found.values()])[0].items():
            if name in found and not short_of(c, a.runs) and needs_retry(c):
                print(name)


def suite_check(a):
    """eval-run.sh's exit status for its plain cases, under case_passes: 0 when every named case passes,
    its retry included. A case with no result (the runner crashed before writing one) or with fewer
    runs than asked for (before its retry) fails: what didn't run never counts as passed."""
    found = case_results(a.dir, a.cases)
    retries = case_results(a.retry_dir, found) if a.retry_dir else {}
    first = collect([str(f) for f in found.values()])[0] if found else {}
    cases = collect([str(f) for f in found.values()], [str(f) for f in retries.values()])[0] if found else {}
    bad = []
    for name in a.cases:
        c = cases.get(name)
        if c is None:
            bad.append(name)
            print(f"  not run  {name}   (no result)")
        elif short_of(first[name], a.runs):
            bad.append(name)
            print(f"  short    {name}   {first[name]['runs']} of {a.runs} run(s) came back; the rest didn't run")
        elif not case_passes(c):
            bad.append(name)
        elif c.get("retried") and c["with"] < THRESHOLD:
            print(f"  retried  {name}   one run failed, its retry scored {c['retry_score']}: passes")
    return 1 if bad else 0


def last_suite_line(path, skill):
    """The skill's last non-experiment line in a history file, or None."""
    p = Path(path)
    if not p.is_file():
        return None
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return next((r for r in reversed(rows) if r.get("skill") == skill and not r.get("experiment")), None)


def repeat_retries(prev, cases):
    """The cases retried on this line and on the previous non-experiment line too."""
    if not prev:
        return []
    return sorted(k for k, v in cases.items() if v.get("retried") and prev.get("cases", {}).get(k, {}).get("retried"))


REPEAT_RETRY = "retried on 2 lines in a row: steady this case"


def record(a):
    cases, claude, started = collect(a.results, a.retry_result)
    for name, c in cases.items():
        judge = judge_tag(ROOT / "skills" / a.skill / "evals" / name / "prompt.md")
        if judge:
            c["judge"] = judge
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
        # A case short of its runs fails here as in suite-check, so the line agrees with the exit status.
        "passed": all(case_passes(c) and not short_of(c, a.runs) for c in cases.values()),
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
    line["boundary"] = boundary_check(a.skill, a.base, cases)
    line["passed"] = line["passed"] and line["boundary"]["ok"]
    if a.blinded:
        line["blinded"] = True
    if a.experiment:
        line.update({"experiment": a.experiment, "arm": a.arm, "experiment_run": a.experiment_run})
        # An arm missing a case it should have run, or with a case short of its trials (a killed or
        # errored run), is never scored by experiment-verdict.
        missing = sorted(set(a.expected.split()) - set(cases))
        if missing:
            line["missing"] = missing
        if missing or any(c["runs"] - c.get("errors", 0) < a.runs for c in cases.values()):
            line["incomplete"] = True
    else:
        # A case eval-run.sh ran that left no result (the runner crashed) never drops out of the line.
        missing = sorted(set(a.expected.split()) - set(cases))
        if missing:
            line["missing"] = missing
            line["passed"] = False
            print(f"eval_history: no result for {', '.join(missing)}: the line fails")
        # Warn only: a case that keeps needing its retry is one to steady, but the line still passes.
        for k in repeat_retries(last_suite_line(a.out, a.skill), cases):
            print(f"  {k}: {REPEAT_RETRY}")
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
        print(f"  {'date':<20} {'version':<8} {'tree':<8} {'runs':>4} {'with':>5} {'delta':>6} {'change':>7}  "
              f"pass  cases below {THRESHOLD}")
        prev = {}   # blinded or not -> the last suite run of that kind; the two are never compared
        # blinded or not -> {case: its judge on the last line of that kind that ran it}. Per case, not
        # per line: a case a line skipped (needs-bash on native Windows) keeps its judge from before.
        judges = {}
        last_suite = None   # the last non-experiment line, for the repeat retry warning
        for r in rows:
            low = [k for k, v in r["cases"].items() if v["with"] is not None and v["with"] < THRESHOLD
                   and not case_passes(v)]
            # Below the threshold on its mean, but its one retry passed it (plan 0039): not a failing case.
            saved = sorted(k for k, v in r["cases"].items() if v["with"] is not None and v["with"] < THRESHOLD
                           and case_passes(v))
            d = "" if r["mean_delta"] is None else f"{r['mean_delta']:+.2f}"
            skip = f"  (+{len(r['skipped'])} skipped)" if r.get("skipped") else ""
            blinded = r.get("blinded") is True
            if r.get("experiment"):
                change, note = "", f"  experiment {r['experiment']} arm {r.get('arm')}" + \
                    (" (incomplete)" if r.get("incomplete") else "")
            elif blinded not in prev:
                change = ""
                note = "  new baseline (blinded)" if blinded and prev else ""
                prev[blinded] = r
            else:
                p = prev[blinded]
                change = "" if None in (p["mean_with"], r["mean_with"]) else f"{r['mean_with'] - p['mean_with']:+.2f}"
                # A case graded by another model than last time moved for a reason the skill didn't give.
                seen = judges.get(blinded, {})
                moved = sorted(k for k, v in r["cases"].items() if k in seen and seen[k] != v.get("judge"))
                note = f"  judge changed: {', '.join(moved)}" if moved else ""
                prev[blinded] = r
            if not r.get("experiment"):
                judges.setdefault(blinded, {}).update({k: v.get("judge") for k, v in r["cases"].items()})
                note += "".join(f"  {k}: {REPEAT_RETRY}" for k in repeat_retries(last_suite, r["cases"]))
                last_suite = r
            with_ = "  n/a" if r["mean_with"] is None else f"{r['mean_with']:>5.2f}"
            print(f"  {r['date']:<20} {str(r['version']):<8} {r['tree'][:7]:<8} {r['runs']:>4} "
                  f"{with_} {d:>6} {change:>7}  {'yes' if r['passed'] else 'NO ':<4}  {', '.join(low) or '-'}"
                  f"{'  retried: ' + ', '.join(saved) if saved else ''}{skip}{note}")


def git(*args, check=True):
    # From the repo root: a `skills/<s>` pathspec is read against the current directory, and a run
    # from scripts/ would otherwise see no change at all.
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=ROOT)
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


def tag_list(text):
    """The prompt frontmatter's `tags:` entries in order, repeats kept, flow (`[a, b]`) or block
    (`- a`) style, unquoted. check_eval_edits.py and validate_repo.py read the field the same way."""
    m = re.search(r"^tags:\s*\[([^\]]*)\]", text, re.M)
    if m:
        items = m.group(1).split(",")
    else:
        m = re.search(r"^tags:\s*\n((?:\s+-\s*.*\n?)+)", text, re.M)
        items = re.findall(r"-\s*(.*)", m.group(1)) if m else []
    return [i.strip().strip("\"'") for i in items if i.strip()]


def tags(text):
    """The prompt frontmatter's `tags:` entries as a set (tag_list without order or repeats)."""
    return set(tag_list(text))


def has_base_tag(prompt):
    """True when the prompt's frontmatter `tags:` names the passes-on-base tag."""
    return prompt.is_file() and BASE_TAG in tags(prompt.read_text(encoding="utf-8"))


def failed_run(run):
    """A run the agent finished that scored below the threshold. An errored run (the runner's own
    `error` field: the agent never ran) proves nothing either way: it is counted under `errors`, and
    the boundary check treats it as not run, as base-check does."""
    return not run.get("error") and run["score"] < THRESHOLD


def boundary_tag(prompt):
    """The AC id of the prompt's `boundary:AC-n` tag, or None. validate_repo.py rejects one with no id."""
    if not prompt.is_file():
        return None
    ids = sorted(m.group(1) for t in tags(prompt.read_text(encoding="utf-8"))
                 if (m := re.fullmatch(BOUNDARY_TAG, t)))
    return ids[0] if ids else None


def judge_tag(prompt):
    """The model alias the prompt's `judge:<alias>` tag names, or None when it has no judge tag.
    Exits 2 on a tag eval-run.sh can't pass on (validate_repo.py fails the same ones first)."""
    if not prompt.is_file():
        return None
    # The list, not the set: a repeated judge tag is two judge tags, as validate_repo.py counts it.
    found = [t for t in tag_list(prompt.read_text(encoding="utf-8")) if re.match(JUDGE_LIKE, t)]
    if not found:
        return None
    bad = [t for t in found if not (t.startswith("judge:") and t[len("judge:"):] in JUDGE_MODELS)]
    if bad or len(found) > 1:
        print(f"eval_history: {prompt}: judge tag {', '.join(found)} is not one judge:<{'|'.join(JUDGE_MODELS)}>",
              file=sys.stderr)
        sys.exit(2)
    return found[0].split(":", 1)[1]


def judge_cmd(a):
    print(judge_tag(Path(a.prompt)) or "")


# The folder the runner makes per run (claude plugin eval names it `claude-eval-XXXX`), holding out/trace.jsonl.
RUNNER_TEMP_PREFIX = "claude-eval-"


def drop_tree(path):
    """Remove a folder the runner kept with --keep-temp. It seals its scaffold read-only (on Windows,
    as read-only files), so everything is made writable first; a symlink is never followed, so
    nothing outside the folder changes. Prints the folder when it can't be removed."""
    def writable(p, mode):
        try:
            os.chmod(p, os.stat(p).st_mode | mode)
        except OSError:
            pass
    if os.path.islink(path) or not os.path.isdir(path):
        return
    writable(path, stat.S_IRWXU)
    for p, dirs, files in os.walk(path):
        for d in dirs:
            if not os.path.islink(os.path.join(p, d)):
                writable(os.path.join(p, d), stat.S_IRWXU)
        for f in files:
            if not os.path.islink(os.path.join(p, f)):
                writable(os.path.join(p, f), stat.S_IWUSR)
    shutil.rmtree(path, ignore_errors=True)
    if os.path.exists(path):
        print(f"eval-run: couldn't remove the runner's kept folder {path}")


def failed_or_errored(run):
    """A run whose trace is worth keeping: it errored, or scored below the threshold (no score counts)."""
    score = run.get("score")
    return bool(run.get("error")) or not isinstance(score, (int, float)) or score < THRESHOLD


# Cases tagged `trigger` test whether the skill loads at all; their graders judge that, so the
# skill-load check (ledger item 0025) leaves them alone.
TRIGGER_TAG = "trigger"


def skill_check_exempt(prompt):
    """The one place that decides whether a case skips the skill-load check: it does when its prompt.md
    carries the `trigger` tag. keep-traces and the unchecked fallback both ask here."""
    return bool(prompt) and Path(prompt).is_file() and TRIGGER_TAG in tags(Path(prompt).read_text(encoding="utf-8"))


def unchecked(a):
    """eval-run.sh's fallback when keep-traces itself failed: the skill-load check didn't run, so every
    with run that didn't error scores 0 as skillNotChecked, unless the case is exempt."""
    if skill_check_exempt(a.prompt):
        return
    p = Path(a.result)
    r = json.loads(p.read_text(encoding="utf-8"))
    for c in r.get("cases") or []:
        for run in (c.get("arms") or {}).get("with") or []:
            if isinstance(run, dict) and not run.get("error"):
                run.update(score=0.0, passed=False, skillNotChecked=True)
    r["rescored"] = "skill-load check (ledger item 0025) failed to run: with runs scored 0, aggregates predate it"
    p.write_text(json.dumps(r), encoding="utf-8")


MIN_EVIDENCE = 30   # a line of SKILL.md's body this long, found in a tool's output, shows the file was read


def canon(path):
    """A path in one form for comparing: forward slashes, `/c/...` as `c:/...`, a lower-case drive letter,
    normalized. Git Bash's `/tmp`, which maps to a Windows folder the trace doesn't name, stays as it is."""
    p = str(path).replace("\\", "/")
    m = re.match(r"^/([A-Za-z])(/|$)", p)
    if m:
        p = f"{m.group(1)}:/{p[3:]}"
    p = posixpath.normpath(p)
    return p[0].lower() + p[1:] if re.match(r"^[A-Za-z]:", p) else p


def absolute(path):
    """An absolute path in canon form; None for a relative one, whose folder the check doesn't follow."""
    path = str(path)
    return canon(path) if path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:[/\\]", path) else None


def staged_plugin(event, skill):
    """(raw path, canonical path) of the plugin under test, from the trace's init event: the `plugins` entry
    named after the skill and staged inline (`source` ending in `@inline`). None when there's none: an
    installed copy with the same name isn't the text under test."""
    if not (isinstance(event, dict) and event.get("type") == "system" and event.get("subtype") == "init"):
        return None
    named = [p for p in event.get("plugins") or [] if isinstance(p, dict) and p.get("name") == skill
             and p.get("path") not in (None, "", "builtin") and str(p.get("source") or "").endswith("@inline")]
    return (str(named[0]["path"]), canon(named[0]["path"])) if named else None


def skill_body_lines(plugin):
    """The lines of the staged SKILL.md's body (its frontmatter left out) long enough to count as evidence
    of a read; empty when the file can't be read, so nothing counts."""
    try:
        lines = (Path(plugin) / "SKILL.md").read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return set()
    if lines and lines[0].strip() == "---":
        ends = [i for i, l in enumerate(lines[1:], 1) if l.strip() == "---"]
        lines = lines[ends[0] + 1:] if ends else []
    return {l.strip() for l in lines if len(l.strip()) >= MIN_EVIDENCE}


# The only Bash command that counts as a read of the staged SKILL.md: the whole command is one `cat`, `head`
# or `tail` (numeric options only) of that file, named by its absolute path, or as `SKILL.md` or `./SKILL.md`
# after a `cd` to the staged plugin's absolute path and `&&` (after a `;`, a failed cd would read the file in
# the folder the shell was in). No path may hold a `..` segment, which the comparison would fold away. Anything more (another part, a pipe, a redirect, a
# comment, a variable, another program) counts for nothing: shell can reach another copy of the skill, or
# print text the agent typed, in more ways than a parser can follow, so a read done that way scores 0, which
# is the safe side to be wrong on. The pattern backtracks at most once per option, so a long command
# (a heredoc, a blob) matches in linear time.
# A word: single-quoted, double-quoted with nothing the shell would expand, or bare with no shell syntax in
# it (a backslash included: the shell drops it as an escape, while canon reads it as a folder separator).
_WORD = r"""'[^'\n]*'|"[^"$`\\\n]*"|[^\s'"\\;&|<>()$`*?\[\]{}#!~]+"""
BASH_READ = re.compile(
    rf"[ \t]*(?:cd[ \t]+(?P<dir>{_WORD})[ \t]*&&[ \t]*)?(?:cat|head|tail)"
    rf"(?:[ \t]+-n?[0-9]+|[ \t]+-n[ \t]+[0-9]+)*[ \t]+(?P<file>{_WORD})[ \t]*")


def bash_reads_staged(command, staged):
    """Whether the Bash command is exactly a read of the staged SKILL.md (BASH_READ)."""
    m = BASH_READ.fullmatch(command)
    if not m:
        return False
    file, folder = m.group("file").strip("\"'"), (m.group("dir") or "").strip("\"'")
    if ".." in re.split(r"[/\\]", file) + re.split(r"[/\\]", folder):
        return False
    if m.group("dir") is None:
        return absolute(file) == staged
    folder = absolute(folder)
    return file in ("SKILL.md", "./SKILL.md") and folder is not None and canon(f"{folder}/SKILL.md") == staged


def result_text(block):
    """A tool_result's output as one string, whether its content is a string or a list of text blocks."""
    content = block.get("content")
    if isinstance(content, list):
        return "\n".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
    return str(content or "")


def loaded_skill(trace, skill):
    """True when the trace shows the skill under test loaded: a `Skill` tool call naming it (the staged
    copy's `<skill>:<skill>`, or the bare `<skill>`) whose tool_result came back without an error, or a read
    of the staged copy's SKILL.md whose output holds a line of that file's body: a Read of exactly that
    path, or a Bash command that is exactly a read of it (bash_reads_staged). The plugin comes from the
    init event and the body from the staged file; with either missing, only a Skill call counts. False when it holds none; None when
    there's no trace to read: no file, or no line in it that parses as an event."""
    try:
        lines = Path(trace).read_text(encoding="utf-8").splitlines()
    except (OSError, TypeError, ValueError):
        return None
    names, events, calls, reads, results = (skill, f"{skill}:{skill}"), 0, set(), set(), {}
    plugin = staged = None
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        events += isinstance(event, dict)
        found = None if plugin else staged_plugin(event, skill)
        if found:
            plugin, staged = found[0], f"{found[1]}/SKILL.md"
        message = event.get("message") if isinstance(event, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict):
                continue
            tool_input = block.get("input") if isinstance(block.get("input"), dict) else {}
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                if tool_input.get("skill") in names:
                    calls.add(block.get("id"))
            elif block.get("type") == "tool_use" and block.get("name") == "Read" and staged:
                if tool_input.get("file_path") and canon(tool_input["file_path"]) == staged:
                    reads.add(block.get("id"))
            elif block.get("type") == "tool_use" and block.get("name") == "Bash" and staged:
                if bash_reads_staged(str(tool_input.get("command") or ""), staged):
                    reads.add(block.get("id"))
            elif block.get("type") == "tool_result":
                text = result_text(block)
                results.setdefault(block.get("tool_use_id"), []).append((bool(block.get("is_error")), text))
    # A call counts once its result came back without an error: an unknown skill name, say, loads nothing.
    if any(not err for c in calls for err, _ in results.get(c, [])):
        return True
    # A read counts on what came back: a missing file, or a read of only the frontmatter, returns no body line.
    body = skill_body_lines(plugin) if reads else set()
    if any(l in text for r in reads for _, text in results.get(r, []) for l in body):
        return True
    return False if events else None


SKILL_NOT_LOADED = 3   # keep-traces' exit status when it failed a run for never loading the skill


def keep_traces(a):
    """Copy the trace of each run that scored below the threshold, or errored, next to its case's
    JSON as `<case>.<arm>-run<N>.trace.jsonl`, and name each such run whose trace is gone. Once every
    run is handled, remove each `claude-eval-*` folder holding a trace, for a runner that kept it
    outside the TMPDIR eval-run.sh gave it. Exits 0 whatever it finds: a missing trace or a result it
    can't read changes no verdict (plan 0037).

    With --skill (ledger item 0025), first: a `with` run that didn't error and whose trace holds no
    `Skill` call naming the skill scores 0 and is marked `skillNotLoaded` in the result file, so every
    later step counts it as failed. One with no readable trace scores 0 too, marked `skillNotChecked`:
    a check that couldn't run never passes. keep-traces then exits SKILL_NOT_LOADED. A case tagged
    `trigger` (in --prompt) and the `without` arm are left as they are; check_eval_edits.py lists every
    case that gains that tag, for the user to confirm."""
    try:
        eval_result = json.loads(Path(a.result).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if not isinstance(eval_result, dict):
        return
    dest = Path(a.dest)
    skill = getattr(a, "skill", None)
    if skill and skill_check_exempt(a.prompt):
        skill = None
    unloaded = 0
    holders = set()
    for case in eval_result.get("cases") or []:
        arms = case.get("arms") if isinstance(case, dict) else None
        for arm, runs in (arms.items() if isinstance(arms, dict) else []):
            for n, run in enumerate(runs if isinstance(runs, list) else [], 1):
                if not isinstance(run, dict):
                    continue
                trace = run.get("tracePath") if isinstance(run.get("tracePath"), str) else None
                # The runner writes <tmp>/claude-eval-XXXX/out/trace.jsonl; take the nearest such folder.
                holder = next((d for d in Path(trace).parents if d.name.startswith(RUNNER_TEMP_PREFIX)), None) \
                    if trace else None
                if holder:
                    holders.add(holder)
                if skill and arm == "with" and not run.get("error"):
                    loaded = loaded_skill(trace, skill) if trace else None
                    if loaded is False:
                        run.update(score=0.0, passed=False, skillNotLoaded=True)
                        unloaded += 1
                        print(f"eval-run: with run {n} never loaded the skill {skill}: it scores 0")
                    elif loaded is None:
                        run.update(score=0.0, passed=False, skillNotChecked=True)
                        unloaded += 1
                        print(f"eval-run: with run {n} has no readable trace, so the skill load wasn't checked: it scores 0")
                if not failed_or_errored(run):
                    continue
                name = f"{case.get('name')}.{arm}-run{n}.trace.jsonl"
                try:
                    shutil.copyfile(trace, dest / name)
                    print(f"eval-run: kept the trace of {arm} run {n}: {dest / name}")
                except (OSError, TypeError) as e:
                    print(f"eval-run: {arm} run {n} has no trace to keep ({trace or 'no tracePath'}: {e})")
    # After the loop: two runs may share one holder, and the first must not take the second's trace.
    for holder in sorted(holders):
        drop_tree(holder)
    if unloaded:
        # The runner's own aggregates still count the old scores; collect reads only the runs.
        eval_result["rescored"] = "skill-load check (ledger item 0025): runs rescored, aggregates are the runner's"
        Path(a.result).write_text(json.dumps(eval_result), encoding="utf-8")
        sys.exit(SKILL_NOT_LOADED)


def skill_boundary_cases(skill):
    """{case: AC id} for every case of the skill tagged `boundary:AC-n`."""
    evals = ROOT / "skills" / skill / "evals"
    found = {p.parent.name: boundary_tag(p) for p in sorted(evals.glob("*/prompt.md"))} if evals.is_dir() else {}
    return {c: ac for c, ac in found.items() if ac}


def skill_text_changed(skill, base):
    """True when any file of skills/<skill>/ outside evals/ differs from the base (committed, staged,
    unstaged or untracked), when the skill didn't exist there, or when there is no base to compare with."""
    if not base:
        return True
    if subprocess.run(["git", "cat-file", "-e", f"{base}:skills/{skill}"], capture_output=True, cwd=ROOT).returncode:
        return True
    spec = ["--", f"skills/{skill}", f":(exclude)skills/{skill}/evals"]
    return bool(git("diff", "--name-only", base, *spec).strip()
                or git("ls-files", "--others", "--exclude-standard", *spec).strip())


def boundary_check(skill, base, cases):
    """When the skill text changed since the base, each boundary case needs BOUNDARY_RUNS or more runs
    that didn't error, and not one failed run. The record's `boundary` block; `ok` is ANDed into `passed`."""
    tagged = skill_boundary_cases(skill)
    sha = git("rev-parse", "--verify", "--quiet", base + "^{commit}").strip() if base else None
    changed = skill_text_changed(skill, base)
    short, failed = [], []
    if changed:
        for c, ac in tagged.items():
            got = cases.get(c, {})
            clean = got.get("runs", 0) - got.get("errors", 0)
            bad = got.get("failed_runs", 0)
            if bad:
                failed.append(c)
                print(f"  boundary  {c} ({ac}): {bad} of {clean} run(s) failed; every run must score >= {THRESHOLD}")
            elif clean < BOUNDARY_RUNS:
                short.append(c)
                print(f"  boundary  {c} ({ac}): {clean} clean run(s); needs {BOUNDARY_RUNS} runs when the skill "
                      "text changed (an errored run counts as not run)")
    ok = not short and not failed
    if not ok:
        print(f"boundary check: {len(failed) + len(short)} boundary case(s) short of {BOUNDARY_RUNS} passing runs "
              "on changed skill text. A rule its cases read both ways shows up here: fix its wording.")
    return {"base": sha, "text_changed": changed, "cases": tagged, "short": short, "failed": failed, "ok": ok}


def boundary_check_cmd(a):
    """eval-run.sh's exit status for the boundary check, recorded or not (pre-push records nothing)."""
    cases = collect(a.results)[0] if a.results else {}
    return 0 if boundary_check(a.skill, a.base, cases)["ok"] else 1


def boundary_cases(a):
    """The boundary cases that need BOUNDARY_RUNS runs: all of them when the skill text changed, else none."""
    if skill_text_changed(a.skill, a.base):
        for c in skill_boundary_cases(a.skill):
            print(c)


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


def reaches_back(base, push_base):
    """True when base is push_base or one of its ancestors."""
    return bool(base) and subprocess.run(["git", "merge-base", "--is-ancestor", base, push_base],
                                         capture_output=True, cwd=ROOT).returncode == 0


def covered(a):
    """0 when a passing line in the history (stdin) covers this tree. With --need-base, the line must
    also have run the base check against a base that reaches back to --push-base: a check against a
    later commit (say the branch's own HEAD) compares the change with itself. With --need-boundary,
    the line's boundary check must have treated the skill text as changed, or compared it with a base
    that reaches back to --push-base: a later base makes changed text look unchanged."""
    for l in sys.stdin.read().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        # An experiment arm ran other text under this tree's hash: it never covers the skill as written.
        if r.get("tree") != a.tree or r.get("passed") is not True or r.get("experiment"):
            continue
        if a.need_base and not (r.get("base_checked") and reaches_back(r.get("base"), a.push_base)):
            continue
        if a.need_boundary:
            b = r.get("boundary")
            if not b or not (b.get("text_changed") or reaches_back(b.get("base"), a.push_base)):
                continue
        return 0
    return 1


def prereg_cmd(a):
    """For eval-run.sh --experiment: validate the prereg (validate_repo.py owns the rules), then print
    `trials N` and one `arm <name> <file>` line per arm, the control first with `-` (the skill's own text)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import validate_repo
    path = validate_repo.find_prereg(ROOT, a.id)
    if path is None:
        print(f"eval_history: no single experiments/{a.id}-*.yaml", file=sys.stderr)
        return 2
    problems = []
    p = validate_repo.check_prereg(path, ROOT, problems)
    if not problems and p.get("skill") != a.skill:
        problems.append(f"{path.name}: prereg is for skill `{p.get('skill')}`, not `{a.skill}`")
    if problems:
        for msg in problems:
            print(f"eval_history: {msg}", file=sys.stderr)
        return 2
    print(f"trials {int(p['trials'])}")
    print(f"arm {p['control']} -")
    for arm, f in p["variants"].items():
        print(f"arm {arm} {f}")
    return 0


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
    r.add_argument("--blinded", action="store_true", help="the run went through eval-run.sh's staged copy")
    r.add_argument("--experiment", default=None, help="the prereg id this arm belongs to")
    r.add_argument("--arm", default=None)
    r.add_argument("--experiment-run", default=None, help="one id shared by every arm of one experiment run")
    r.add_argument("--expected", default="", help="the cases that should have a result, space-separated: "
                   "with --experiment, the arm's; otherwise the suite's, and one missing fails the line")
    r.add_argument("--retry-result", action="append", default=[],
                   help="one result file of eval-run.sh's retry of a case (repeatable)")
    r.add_argument("results", nargs="+")
    pr = sub.add_parser("prereg")
    pr.add_argument("--skill", required=True)
    pr.add_argument("--id", required=True)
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
    v.add_argument("--need-boundary", action="store_true")
    v.add_argument("--push-base", help="with --need-base or --need-boundary: the base the pushed branch started from")
    k = sub.add_parser("boundary-cases")
    k.add_argument("--skill", required=True)
    k.add_argument("--base", default=None)
    bc = sub.add_parser("boundary-check")
    bc.add_argument("--skill", required=True)
    bc.add_argument("--base", default=None)
    bc.add_argument("results", nargs="*")
    j = sub.add_parser("judge")
    j.add_argument("--prompt", required=True)
    kt = sub.add_parser("keep-traces")
    kt.add_argument("--result", required=True, help="one `claude plugin eval --json` output")
    kt.add_argument("--dest", required=True, help="the folder the case's JSON is in")
    kt.add_argument("--skill", help="fail each with run that never loaded this skill (ledger item 0025)")
    kt.add_argument("--prompt", help="the case's prompt.md: a case tagged trigger is exempt")
    un = sub.add_parser("unchecked", help="score a result's with runs 0 when keep-traces failed (eval-run.sh)")
    un.add_argument("--result", required=True)
    un.add_argument("--prompt", required=True, help="the case's prompt.md: a case tagged trigger is exempt")
    rc = sub.add_parser("retry-cases")
    rc.add_argument("--dir", required=True, help="the results folder holding <case>.json")
    rc.add_argument("--runs", type=int, required=True, help="the runs per case eval-run.sh asked for")
    rc.add_argument("cases", nargs="*")
    sc = sub.add_parser("suite-check")
    sc.add_argument("--dir", required=True, help="the results folder holding <case>.json")
    sc.add_argument("--runs", type=int, required=True, help="the runs per case eval-run.sh asked for")
    sc.add_argument("--retry-dir", default=None, help="the folder holding the retries' <case>.json")
    sc.add_argument("cases", nargs="*")
    a = ap.parse_args()
    if a.cmd == "record":
        if a.experiment and not (a.arm and a.experiment_run and a.expected):
            ap.error("record --experiment needs --arm, --experiment-run and --expected")
        record(a)
    elif a.cmd == "prereg":
        sys.exit(prereg_cmd(a))
    elif a.cmd == "trend":
        trend(a)
    elif a.cmd == "changed-cases":
        changed_cases(a)
    elif a.cmd == "base-check":
        sys.exit(base_check(a))
    elif a.cmd == "covered":
        if (a.need_base or a.need_boundary) and not a.push_base:
            ap.error("covered --need-base and --need-boundary need --push-base")
        sys.exit(covered(a))
    elif a.cmd == "boundary-cases":
        boundary_cases(a)
    elif a.cmd == "boundary-check":
        sys.exit(boundary_check_cmd(a))
    elif a.cmd == "judge":
        judge_cmd(a)
    elif a.cmd == "keep-traces":
        keep_traces(a)
    elif a.cmd == "unchecked":
        unchecked(a)
    elif a.cmd == "retry-cases":
        retry_cases(a)
    elif a.cmd == "suite-check":
        sys.exit(suite_check(a))


if __name__ == "__main__":
    main()
