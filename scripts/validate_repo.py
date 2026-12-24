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
    eval_history.py's boundary check reads only that form, so a bare one would pin nothing."""
    for p in sorted(Path(skill_dir).glob("evals/*/prompt.md")):
        for t in eval_tags(p.read_text(encoding="utf-8")):
            if t.startswith("boundary") and not BOUNDARY_TAG.fullmatch(t):
                problems.append(f"{name}: evals/{p.parent.name} tag '{t}' is not boundary:AC-<n>")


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
