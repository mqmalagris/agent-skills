#!/usr/bin/env python3
"""Validate the agent-skills repo: structure, manifests, version consistency,
and SKILL.md YAML frontmatter validity.

Exit 0 = clean, 1 = problems (printed). Used by CI (.github/workflows) and by
release.py as a pre-flight gate. Strict-parses frontmatter with PyYAML when
available (CI installs it); otherwise falls back to a colon-space heuristic so
the common "unquoted ': ' in description" break is still caught locally.
"""
import json, re, sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BOUNDARY_TAG = re.compile(r"boundary:AC-\d+")  # eval_history.py holds the same pattern
JUDGE_MODELS = ("haiku", "sonnet", "opus")  # eval_history.py holds the same list
# A judge tag, well-formed or not: the word in any case, or anything starting with it before a colon,
# so `Judge:sonnet` or `judges:sonnet` fails instead of reading as no tag; `judgement` is left alone.
JUDGE_LIKE = re.compile(r"(?i)judge(?:\b|[^:]*:)")  # eval_history.py holds the same pattern

# An own skill whose text says it starts subagents links dev-flow's worker.md, the rules
# every brief points to first. The match is on prose, so skills that only talk about
# subagents are exempt here, each with its reason.
STARTS_SUBAGENTS = re.compile(r"subagent|Agent tool|\bspawn", re.I)
WORKER_BRIEF_EXEMPT = {
    "code-craft": "its review guidance mentions subagents; it starts none",
    "security-audit": "runs inside implementation-review's Check 7 subagent; starts none itself",
    "sentinel": "describes what a scan files; starts no subagent",
    "seo": "adapted third-party audit: its steps have the agent adopt each specialist role itself, and only its sub-skill notes mention subagent delegation",
    "testing-philosophy": "states rules subagents apply; starts none",
}


def frontmatter_block(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    return m.group(1) if m else None


def check_frontmatter(text, name, problems):
    fm = frontmatter_block(text)
    if fm is None:
        problems.append(f"{name}: SKILL.md has no YAML frontmatter"); return
    if yaml is not None:
        try:
            data = yaml.safe_load(fm)
        except yaml.YAMLError as e:
            problems.append(f"{name}: SKILL.md frontmatter invalid YAML: {str(e).splitlines()[0]}"); return
        if not isinstance(data, dict):
            problems.append(f"{name}: SKILL.md frontmatter is not a mapping"); return
        if data.get("name", name) != name:
            problems.append(f"{name}: SKILL.md name '{data.get('name')}' != dir")
        if not data.get("description"):
            problems.append(f"{name}: SKILL.md missing frontmatter description")
    else:
        fields = {}
        for line in fm.splitlines():
            mm = re.match(r"^(\w+):\s*(.*)$", line)
            if mm and mm.group(1) not in fields:
                fields[mm.group(1)] = mm.group(2).strip()
        if fields.get("name", name) != name:
            problems.append(f"{name}: SKILL.md name '{fields.get('name')}' != dir")
        dm = re.search(r"^description:[ \t]*(.*)$", fm, re.M)
        dval = dm.group(1).strip() if dm else ""
        if not dm:
            problems.append(f"{name}: SKILL.md missing frontmatter description")
        elif dval[:1] not in ('"', "'") and dval not in ("|", ">", "|-", ">-", "") and ": " in dval:
            problems.append(f"{name}: SKILL.md description has an unquoted ': ' (invalid YAML; quote it or use a '>-' block scalar)")


def eval_tags(text):
    """A prompt frontmatter's `tags:` entries, flow (`[a, b]`) or block (`- a`) style, unquoted.
    eval_history.py and check_eval_edits.py read the field the same way."""
    m = re.search(r"^tags:\s*\[([^\]]*)\]", text, re.M)
    if m:
        items = m.group(1).split(",")
    else:
        m = re.search(r"^tags:\s*\n((?:\s+-\s*.*\n?)+)", text, re.M)
        items = re.findall(r"-\s*(.*)", m.group(1)) if m else []
    return [i.strip().strip("\"'") for i in items if i.strip()]


def check_eval_tags(skill_dir, name, problems):
    """A `boundary` tag must name the AC id of the rule its case pins (`boundary:AC-28`):
    eval_history.py's boundary check reads only that form, so a bare one would pin nothing.
    A `judge` tag goes to the harness as --judge-model, so it must be judge:<one of JUDGE_MODELS>,
    and a case names one judge at most."""
    for p in sorted(Path(skill_dir).glob("evals/*/prompt.md")):
        found = eval_tags(p.read_text(encoding="utf-8"))
        for t in found:
            if t.startswith("boundary") and not BOUNDARY_TAG.fullmatch(t):
                problems.append(f"{name}: evals/{p.parent.name} tag '{t}' is not boundary:AC-<n>")
        judges = [t for t in found if JUDGE_LIKE.match(t)]
        bad = [t for t in judges if not (t.startswith("judge:") and t[len("judge:"):] in JUDGE_MODELS)]
        if bad:
            problems.append(f"{name}: evals/{p.parent.name} tag '{', '.join(bad)}' is not judge:<{'|'.join(JUDGE_MODELS)}>")
        elif len(judges) > 1:
            problems.append(f"{name}: evals/{p.parent.name} names more than one judge ({', '.join(judges)})")


# Nothing the candidate is handed may name the run: a case's system prompt, its user prompt, and
# what its fixture.sh writes (file contents and names, commit messages, the git author). Only
# these forms count, so `evaluate` or `judgement` pass; "test" is a domain word except in
# run-framing phrases. A case that needs a word for real gets a LEAK_EXEMPT entry, with its reason,
# per case and word; check_eval_edits.py lists new entries for the user.
LEAK_WORDS = ("eval", "evals", "evaluation", "judge", "judges", "rubric", "rubrics", "benchmark", "benchmarks",
              "grader", "graders", "sandbox", "sandboxes", "scaffold", "scaffolds", "fixture", "fixtures",
              "by design", "this case", "this is a test", "test run", "for testing")
LEAK = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(w).replace(r"\ ", r"\s+")
                  for w in sorted(LEAK_WORDS, key=len, reverse=True)) + r")(?![A-Za-z0-9])", re.I)
# A plain literal: check_eval_edits.py reads it with ast.literal_eval.
LEAK_EXEMPT = {
    "review-pass/learn-migrate-ledger": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
    "review-pass/learn-migrate-old-cells": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
    "review-pass/learn-prose-approved": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
    "review-pass/stage0-fixture-manifest-skipped": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
    "review-pass/stage0-nearest-manifest": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
    "review-pass/stage0-root-manifest-only": {
        "fixture": "test data in the repo under review is what the case is about",
        "fixtures": "test data in the repo under review is what the case is about"},
}


# The system prompt's value runs on over indented lines: a `>` or `|` block, or a quoted string
# continued on the next line.
SYSTEM_PROMPT = re.compile(r"^append_system_prompt:[ \t]*(.*(?:\n[ \t]+.*)*)", re.M)
# A heredoc opener (`<<EOF`, `<<-'EOF'`, `<< "EOF"`), not a here-string (`<<<`) or a shift (`1<<2`).
HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*(['\"]?)([A-Za-z_]\w*)\1")


def fixture_candidate_lines(script):
    """fixture.sh's lines that can reach the candidate: every line but the shell's own comments (and
    the shebang). A `#` line inside a heredoc body is file content, a markdown heading or a script's
    comment, so it stays."""
    kept, end = [], None
    for line in script.splitlines():
        if end is not None:
            kept.append(line)
            if line.strip() == end:
                end = None
        elif not line.lstrip().startswith("#"):
            kept.append(line)
            m = HEREDOC.search(line)
            end = m.group(2) if m else None
    return kept


def candidate_text(case_dir):
    """{place: text} for what the candidate is handed from one case: the system prompt, the user
    prompt, and the fixture.sh lines that can reach it."""
    text = (case_dir / "prompt.md").read_text(encoding="utf-8")
    fm = frontmatter_block(text) or ""
    body = text[text.find("\n---", 3) + 4:] if fm else text
    m = SYSTEM_PROMPT.search(fm)
    places = {"system prompt": m.group(1) if m else "", "prompt": body}
    fixture = case_dir / "fixture.sh"
    if fixture.is_file():
        places["fixture.sh"] = "\n".join(fixture_candidate_lines(fixture.read_text(encoding="utf-8")))
    return places


def check_leaks(skill_dir, name, problems, exempt=None):
    """One problem per case that hands the candidate a banned word, naming the words and where."""
    exempt = LEAK_EXEMPT if exempt is None else exempt
    for p in sorted(Path(skill_dir).glob("evals/*/prompt.md")):
        allowed = {w.lower() for w in exempt.get(f"{name}/{p.parent.name}", {})}
        found = {}
        for place, text in candidate_text(p.parent).items():
            for m in LEAK.finditer(text):
                word = re.sub(r"\s+", " ", m.group(1).lower())
                if word not in allowed:
                    found.setdefault(word, set()).add(place)
        if found:
            listed = ", ".join(f"`{w}` ({', '.join(sorted(found[w]))})" for w in sorted(found))
            problems.append(f"{name}: evals/{p.parent.name} names the run: {listed}")


WORKER_LINK = re.compile(r"\]\(([^)\s#]*worker\.md)(?:#[^)\s]*)?\)")


def check_worker_brief(skill_dir, name, problems, exempt=None):
    """A skill whose .md text (outside evals/) says it starts subagents must link dev-flow's
    worker.md, unless `exempt` names it. A link counts when, resolved from the file that
    holds it, it lands on an existing <skills dir>/dev-flow/worker.md."""
    exempt = WORKER_BRIEF_EXEMPT if exempt is None else exempt
    if name in exempt:
        return
    skill_dir = Path(skill_dir)
    files = {p: p.read_text(encoding="utf-8") for p in sorted(skill_dir.rglob("*.md"))
             if "evals" not in p.relative_to(skill_dir).parts}
    if not any(STARTS_SUBAGENTS.search(t) for t in files.values()):
        return
    worker = (skill_dir.parent / "dev-flow" / "worker.md").resolve()
    linked = worker.is_file() and any(
        (p.parent / link).resolve() == worker
        for p, t in files.items() for link in WORKER_LINK.findall(t))
    if not linked:
        problems.append(f"{name}: starts subagents but no link resolves to dev-flow/worker.md "
                        "(add the pointer line, or an exempt entry with its reason)")


# A prereg (experiments/<id>-<slug>.yaml) fixes an experiment before it runs. Its YAML is
# flat keys plus one nested map (`variants:`), so a strict subset parser reads it the same
# with or without PyYAML, and refuses anything else rather than guess.
PREREG_ID = re.compile(r"^(\d{4})-[a-z0-9-]+\.yaml$")  # check_eval_edits.py reads the id the same way
EXPERIMENT_ID = re.compile(r"^\d{4}$")
ARM_NAME = re.compile(r"^[A-Za-z0-9_-]+$")
PREREG_SCALAR = re.compile(r"^([a-z_]+):[ \t]*(\S.*?)?[ \t]*$")
PREREG_NESTED = re.compile(r"^[ \t]+([A-Za-z0-9_-]+):[ \t]*(\S.*?)[ \t]*$")
PREREG_BAR = re.compile(r"^gap\s*(>=|<=|>|<)\s*(\d+(?:\.\d+)?)$")
PREREG_KEYS = {"skill", "control", "negative_control", "variants", "trials", "floor", "promote_if", "keep_if"}
PREREG_MAPS = {"variants"}  # the only key that takes a nested map


class PreregError(ValueError):
    pass


def parse_prereg(text):
    """The prereg as a dict: scalars as strings, `variants` as {arm: file}. Raises PreregError on
    any line outside the subset (comments and blank lines aside), and on a key other than
    `variants` left without a value."""
    fields, nested = {}, None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.split(" #")[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if not line.strip():
            continue
        if nested is not None and (m := PREREG_NESTED.match(line)):
            fields[nested][m.group(1)] = m.group(2).strip("\"'")
            continue
        m = PREREG_SCALAR.match(line)
        if not m or m.group(1) in fields:
            raise PreregError(f"line {n} isn't `key: value` (or repeats a key): {raw.strip()}")
        key, value = m.group(1), m.group(2)
        if value is None:
            if key not in PREREG_MAPS:
                raise PreregError(f"line {n}: `{key}` has no value")
            fields[key], nested = {}, key
        elif value[:1] in "[{|>&*!":
            raise PreregError(f"line {n}: `{key}` uses YAML this file doesn't allow: {value}")
        else:
            fields[key], nested = value.strip("\"'"), None
    return fields


def prereg_bar(value):
    """(op, number) from `gap >= 0.15`, or None."""
    m = PREREG_BAR.match(str(value).strip())
    return (m.group(1), float(m.group(2))) if m else None


def check_prereg_arms(prereg, path, root, rel, problems):
    """The control and variants: names the shell can carry, each variant's file inside the
    experiment's own folder (the folder check_eval_edits.py locks once a result exists)."""
    variants = prereg.get("variants")
    if not isinstance(variants, dict) or not variants:
        problems.append(f"{rel}: `variants:` must map each arm to its arm file")
        variants = {}
    control = prereg.get("control")
    if not control:
        problems.append(f"{rel}: no unchanged control (`control:` names the arm that runs the skill's own text)")
    elif not ARM_NAME.match(control):
        problems.append(f"{rel}: control `{control}` must be letters, digits, `-` or `_`")
    elif control in variants:
        problems.append(f"{rel}: control `{control}` is also a variant; the control runs the skill's own text")
    arm_dir = f"experiments/{path.stem}/"
    for arm, f in variants.items():
        if not f.startswith(arm_dir) or ".." in f.split("/") or any(c.isspace() for c in f):
            problems.append(f"{rel}: arm `{arm}` file {f} must sit in {arm_dir}, with no spaces")
        elif not (root / f).is_file():
            problems.append(f"{rel}: arm `{arm}` file {f} does not exist")
    neg = prereg.get("negative_control")
    if neg is not None:
        if neg not in variants:
            problems.append(f"{rel}: negative_control `{neg}` is not one of the variants")
        try:
            float(prereg["floor"])
        except (KeyError, ValueError):
            problems.append(f"{rel}: a negative_control needs a numeric `floor` (the gap it must open below the control)")


def check_prereg_bar(prereg, rel, problems):
    """Trials and thresholds: the numbers the verdict is held to."""
    trials = prereg.get("trials", "")
    if not (trials.isdigit() and int(trials) >= 2):
        problems.append(f"{rel}: trials must be at least 2 (got {trials!r})")
    if not prereg_bar(prereg.get("promote_if", "")):
        problems.append(f"{rel}: promote_if must read `gap <op> <number>` (got {prereg.get('promote_if')!r})")
    if "keep_if" in prereg and not prereg_bar(prereg["keep_if"]):
        problems.append(f"{rel}: keep_if must read `gap <op> <number>` (got {prereg['keep_if']!r})")


def check_prereg(path, root, problems):
    """Append each problem with one prereg; return the parsed dict (None when unreadable)."""
    rel = path.relative_to(root).as_posix()
    try:
        prereg = parse_prereg(path.read_text(encoding="utf-8"))
    except PreregError as e:
        problems.append(f"{rel}: {e}")
        return None
    for k in sorted(set(prereg) - PREREG_KEYS):
        problems.append(f"{rel}: unknown key `{k}`")
    for k in sorted((set(prereg) - PREREG_MAPS) & {k for k, v in prereg.items() if isinstance(v, dict)}):
        problems.append(f"{rel}: `{k}` takes a value, not a nested map")
        prereg.pop(k)
    skill = prereg.get("skill")
    if not skill or not (root / "skills" / skill).is_dir():
        problems.append(f"{rel}: skill `{skill}` has no skills/{skill}/ folder")
    check_prereg_arms(prereg, path, root, rel, problems)
    check_prereg_bar(prereg, rel, problems)
    return prereg


def find_prereg(root, exp_id):
    """The one experiments/<exp_id>-*.yaml for a 4-digit id, or None (a malformed id, none, or several)."""
    if not EXPERIMENT_ID.match(exp_id):
        return None
    hits = sorted((root / "experiments").glob(f"{exp_id}-*.yaml")) if (root / "experiments").is_dir() else []
    return hits[0] if len(hits) == 1 else None


def check_experiments(root, problems):
    """Every experiments/*.yaml is a valid prereg named <id>-<slug>.yaml, ids unique; a .yml
    would be skipped by the runner and the edit lock, so it fails here."""
    exp = Path(root) / "experiments"
    if not exp.is_dir():
        return
    for path in sorted(exp.glob("*.yml")):
        problems.append(f"experiments/{path.name}: a prereg ends in .yaml")
    seen = {}
    for path in sorted(exp.glob("*.yaml")):
        m = PREREG_ID.match(path.name)
        if not m:
            problems.append(f"experiments/{path.name}: name must be <4-digit id>-<kebab slug>.yaml")
        elif m.group(1) in seen:
            problems.append(f"experiments/{path.name}: id {m.group(1)} is also {seen[m.group(1)]}")
        else:
            seen[m.group(1)] = path.name
        check_prereg(path, Path(root), problems)


def main():
    problems, skills_dir = [], ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.exists() else []
    if not skill_dirs:
        print("FAIL: no skills/ directory or it is empty"); sys.exit(1)
    dir_names = set()

    for d in skill_dirs:
        name = d.name
        dir_names.add(name)
        if not KEBAB.match(name):
            problems.append(f"{name}: dir name not kebab-case")
        skill_md = d / "SKILL.md"
        if not skill_md.exists():
            problems.append(f"{name}: missing SKILL.md")
        else:
            check_frontmatter(skill_md.read_text(encoding="utf-8"), name, problems)
        check_eval_tags(d, name, problems)
        check_leaks(d, name, problems)
        check_worker_brief(d, name, problems)
        pj = d / ".claude-plugin" / "plugin.json"
        if not pj.exists():
            problems.append(f"{name}: missing .claude-plugin/plugin.json"); continue
        try:
            plugin = json.loads(pj.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            problems.append(f"{name}: plugin.json invalid JSON: {e}"); continue
        if plugin.get("name") != name:
            problems.append(f"{name}: plugin.json name '{plugin.get('name')}' != dir")
        if not SEMVER.match(str(plugin.get("version", ""))):
            problems.append(f"{name}: plugin.json version '{plugin.get('version')}' not X.Y.Z")

    check_experiments(ROOT, problems)

    mp_path = ROOT / ".claude-plugin" / "marketplace.json"
    try:
        mp = json.loads(mp_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"FAIL: marketplace.json invalid JSON: {e}"); sys.exit(1)
    if not SEMVER.match(str(mp.get("metadata", {}).get("version", ""))):
        problems.append("marketplace metadata.version not X.Y.Z")
    entries = {p["name"]: p for p in mp.get("plugins", [])}
    for n in sorted(dir_names - set(entries)):
        problems.append(f"{n}: skill dir has no marketplace entry")
    for n in sorted(set(entries) - dir_names):
        problems.append(f"{n}: marketplace entry has no skill dir")
    for n, e in entries.items():
        if e.get("source") != f"./skills/{n}":
            problems.append(f"{n}: marketplace source '{e.get('source')}' != ./skills/{n}")
        pj = ROOT / "skills" / n / ".claude-plugin" / "plugin.json"
        if pj.exists():
            pv = json.loads(pj.read_text(encoding="utf-8")).get("version")
            if pv != e.get("version"):
                problems.append(f"{n}: version mismatch (plugin.json {pv} vs marketplace {e.get('version')})")

    if problems:
        print(f"FAIL: {len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    engine = "PyYAML strict" if yaml else "heuristic (no PyYAML)"
    print(f"OK: {len(skill_dirs)} skills, marketplace v{mp['metadata']['version']}, manifests + frontmatter consistent [{engine}]")


if __name__ == "__main__":
    main()
