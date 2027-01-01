#!/usr/bin/env bash
# Run one skill's eval suite on the caller's own Claude login.
#
#   scripts/eval-run.sh <skill> [--record] [--runs N] [--baseline] [--base REF]
#
#   --record    append the result to evals-history/<skill>.jsonl (committed:
#               that file is the trend over time)
#   --runs N    runs per case (default $EVAL_RUNS, else 1)
#   --baseline  also run the no-skill arm and report the delta (2x the runs)
#   --base REF  also run each case added or changed since REF once against the
#               skill folder as it was at REF (the case files from this tree).
#               A case that passes there may not test the change: it must carry
#               the `passes-on-base` tag in its prompt.md `tags:`, or the run
#               fails. The record says which cases passed on the base.
#               It is also the base for the boundary check: when the skill text
#               (skills/<skill>/ outside evals/) changed since REF, or with no
#               --base, each case tagged `boundary:AC-n` runs max(N, 3) times and
#               every run must score >= 0.8 (eval_history.py owns that rule).
#   --base-only with --base: run only the base check and print where its result
#               went, for `eval_history.py record --base-result` when the suite
#               itself was run another way (in chunks, say).
#   --experiment ID  run the prereg experiments/ID-*.yaml instead of the suite:
#               each arm (the control on the skill's own SKILL.md, each variant
#               on its arm file) runs every case `trials` times, and each arm is
#               recorded with its experiment id. eval_history.py's `prereg`
#               validates the file (validate_repo.py owns the rules); an invalid
#               or missing prereg runs nothing. Not with --base or --baseline.
#               Every arm is staged before any runs, and the arms are recorded
#               together once all of them produced a result: 0 then, whatever
#               the arms scored; 1, with nothing recorded, when an arm produced
#               none; 2, with nothing run or recorded, when an arm can't stage.
#
# Every run is blinded: the candidate gets a staged copy of the skill outside the
# repo, the cases under requests/ in place of evals/, so no path it can see names
# the run. A copy that can't be built exits 2 and runs nothing.
#
# A case tagged `judge:<alias>` (haiku, sonnet, opus) in its prompt.md `tags:` is graded by that
# model on every run of it (--judge-model); the record names it (eval_history.py owns the tag).
#
# Kept traces: a run that scored below 0.8, or errored, leaves its trace next to its case's JSON
# as <case>.<arm>-run<N>.trace.jsonl (the base check's in base/, an experiment arm's in its arm
# folder); a passing run keeps none, and no folder the runner kept outlives the call.
#
# Retries: a failing case with exactly one failed run, or every run errored, runs once more in this call
# (retry/ in the results folder) and passes when the retry scores >= 0.8; boundary cases in force,
# the base check and experiment arms get none (eval_history.py owns the rule).
#
# Skill load (ledger item 0025): a with run whose trace holds no Skill call naming the skill (nor a read of
# the staged copy's SKILL.md, see eval_history.py loaded_skill), or has no
# readable trace, scores 0 whatever its graders said, and its trace is kept; a case tagged `trigger`, the
# without arm and the base check are exempt.
#
# With no `claude` on PATH it exits 2 before running anything (under WSL, use a login shell: bash -lc).
#
# $EVAL_PAR cases run at once (default 4).
# Exit 0 when every runnable case passes, its retry included (and the base check holds), 1 otherwise.
# Cases tagged `needs-bash` grant the agent Bash, which the eval runner only
# allows where an OS sandbox exists (Linux, macOS, WSL2); on native Windows
# they are skipped and listed, and the record says which were skipped.

set -uo pipefail

root=$(git rev-parse --show-toplevel) || exit 2
cd "$root" || exit 2

skill=${1:?usage: scripts/eval-run.sh <skill> [--record] [--runs N] [--baseline]}
shift
record=0
runs=${EVAL_RUNS:-1}
ablation=none
base=""
base_only=0
experiment=""
par=${EVAL_PAR:-4}
while [ $# -gt 0 ]; do
  case $1 in
    --record)   record=1 ;;
    --runs)     runs=$2; shift ;;
    --baseline) ablation=with-without ;;
    --base)     base=$2; shift ;;
    --base-only) base_only=1 ;;
    --experiment) experiment=$2; shift ;;
    *) echo "eval-run: unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
if [ -n "$experiment" ] && { [ -n "$base" ] || [ "$ablation" != none ]; }; then
  echo "eval-run: --experiment runs alone (no --base, no --baseline)" >&2; exit 2
fi

[ -d "skills/$skill/evals" ] || { echo "eval-run: $skill has no evals/, nothing to run"; exit 0; }

# The staged copy: <tmp>/<skill>/ holds the skill folder without evals/, and the cases (no
# results) under $EVAL_DIR. An arm file, when given, replaces SKILL.md. Prints the copy's
# plugin folder; fails (nonzero) when any step fails, and the caller then runs nothing.
EVAL_DIR=requests
stage_root=$(mktemp -d 2>/dev/null) || { echo "eval-run: couldn't make a staging folder (TMPDIR=${TMPDIR:-/tmp})" >&2; exit 2; }
# Each runner call gets its own TMPDIR under keep_root, so what --keep-temp keeps lands where it is removed.
keep_root=$(mktemp -d 2>/dev/null) || { rm -rf "$stage_root"; echo "eval-run: couldn't make a temp folder (TMPDIR=${TMPDIR:-/tmp})" >&2; exit 2; }
# The runner seals its scaffold folders read-only, so rm -rf alone can't remove what it kept.
drop_dir() { [ -n "${1:-}" ] && [ -d "$1" ] || return 0; chmod -R u+rwx "$1" 2>/dev/null; rm -rf "$1"; }
export -f drop_dir
export KEEP_ROOT=$keep_root
trap 'drop_dir "$stage_root"; drop_dir "$keep_root"' EXIT
stage_skill() {
  local src=$1 arm_file=${2:-}
  local dest; dest=$(mktemp -d "$stage_root/XXXXXXXX") || return 1
  dest="$dest/$skill"
  mkdir -p "$dest/$EVAL_DIR" || return 1
  tar -C "$src" --exclude=./evals -cf - . | tar -C "$dest" -xf - || return 1
  local c
  for c in "$src"/evals/*/; do
    [ -d "$c" ] || continue
    [ "$(basename "$c")" = results ] && continue
    cp -r "${c%/}" "$dest/$EVAL_DIR/" || return 1  # no trailing slash: BSD cp would copy the contents
  done
  if [ -n "$arm_file" ]; then cp "$arm_file" "$dest/SKILL.md" || return 1; fi
  echo "$dest"
}

# python 3 (this repo's Windows machines may have python 2 first on PATH)
PY=""
for c in python3 python "py -3"; do
  if $c -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)' >/dev/null 2>&1; then PY=$c; break; fi
done
[ -n "$PY" ] || { echo "eval-run: python 3 not found" >&2; exit 2; }
export PY   # run_case runs in xargs subshells and reads each case's judge tag with it

# Every case runs through `claude plugin eval`; without it each one fails in turn, the whole suite long.
command -v claude >/dev/null 2>&1 || {
  echo "eval-run: claude not found on PATH; nothing run. Under WSL, run through a login shell (bash -lc) so ~/.local/bin is on PATH" >&2
  exit 2
}

case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) sandbox=0 ;; *) sandbox=1 ;; esac

# Content hash of the skill as it will be committed (.gitignore'd results
# excluded). The pre-push hook compares this against the pushed tree to know
# a recorded run already covers exactly this content.
tmpidx=$(mktemp)
cp "$(git rev-parse --git-dir)/index" "$tmpidx" 2>/dev/null || : > "$tmpidx"
GIT_INDEX_FILE=$tmpidx git add "skills/$skill" >/dev/null 2>&1
tree=$(GIT_INDEX_FILE=$tmpidx git write-tree --prefix="skills/$skill/")
rm -f "$tmpidx"

stamp=$(date -u +%Y%m%dT%H%M%SZ)
out="skills/$skill/evals/results/_run-$stamp"
mkdir -p "$out"

cases=()
skipped=()
for p in skills/"$skill"/evals/*/prompt.md; do
  [ -f "$p" ] || continue
  if grep -qE '^tags:.*needs-bash' "$p" && [ "$sandbox" = 0 ]; then
    skipped+=("$(basename "$(dirname "$p")")")
  else
    cases+=("$p")
  fi
done

if [ "$base_only" = 1 ]; then
  [ -n "$base" ] || { echo "eval-run: --base-only needs --base REF" >&2; exit 2; }
  cases=()
  skipped=()
  record=0
fi

# Boundary cases (tagged `boundary:AC-n`) run at least 3 times when the skill text changed since
# $base, or with no --base; every one of those runs must pass (eval_history.py boundary-check).
bruns=$runs
[ "$bruns" -lt 3 ] && bruns=3
bnames=" "
if [ "$base_only" = 0 ]; then
  [ -z "$base" ] || git rev-parse --verify --quiet "$base^{commit}" >/dev/null ||
    { echo "eval-run: --base $base is not a commit" >&2; exit 2; }
  bnd_out=$($PY scripts/eval_history.py boundary-cases --skill "$skill" ${base:+--base "$base"}) ||
    { echo "eval-run: couldn't list the boundary cases" >&2; exit 2; }
  bnames=" $(echo ${bnd_out//$'\r'/}) "   # Windows python ends its lines with \r\n
fi
plain=()
boundary=()
for p in ${cases[@]+"${cases[@]}"}; do
  case "$bnames" in *" $(basename "$(dirname "$p")") "*) boundary+=("$p") ;; *) plain+=("$p") ;; esac
done

echo "eval-run: $skill  ${#cases[@]} case(s) x ${runs} run(s)  ablation=$ablation  tree=${tree:0:7}"
[ "${#boundary[@]}" -gt 0 ] && echo "eval-run: ${#boundary[@]} boundary case(s) x ${bruns} run(s): the skill text changed"

run_case() {
  # $6 names the skill for the skill-load check; empty for the base check. An argument, not an exported
  # variable: the agent under test inherits run_case's environment, and must not learn the skill's name.
  local p=$1 runs=$2 ablation=$3 sandbox=$4 out=$5 skill=${6:-}
  local name; name=$(basename "$(dirname "$p")")
  local tools=(Write)
  [ "$sandbox" = 1 ] && tools+=(Bash)
  # A case tagged judge:<alias> is graded by that model; every path that runs a case comes through here.
  local judge judge_args=()
  judge=$($PY scripts/eval_history.py judge --prompt "$p" 2>"$out/$name.log") ||
    { echo "  FAIL  $name   (judge tag: $out/$name.log)"; return 1; }
  judge=${judge//$'\r'/}
  [ -n "$judge" ] && judge_args=(--judge-model "$judge")
  # --keep-temp keeps each run's trace past the run, in a TMPDIR of this call's own.
  local calltmp wintmp rc=0
  calltmp=$(mktemp -d "$KEEP_ROOT/XXXXXXXX") || { echo "  FAIL  $name   (couldn't make its temp folder)"; return 1; }
  # On native Windows the runner takes its temp folder from TEMP/TMP, not TMPDIR, and in Windows form.
  wintmp=$calltmp
  command -v cygpath >/dev/null 2>&1 && wintmp=$(cygpath -w "$calltmp")
  # --scaffold: fixture scripts are this repo's own code. --eval-dir: the staged copy's case folder.
  TMPDIR=$calltmp TEMP=$wintmp TMP=$wintmp claude plugin eval "$p" --runs "$runs" --ablation "$ablation" --no-publish --trust-plugin \
       --eval-dir "$EVAL_DIR" --threshold 0.8 --scaffold --keep-temp --allow-tools "${tools[@]}" ${judge_args[@]+"${judge_args[@]}"} \
       --json "$out/$name.json" >"$out/$name.log" 2>&1 || rc=1
  # A run below 0.8, or errored, leaves its trace next to the case's JSON; then nothing kept stays.
  # A with run that never loaded the skill scores 0 there (ledger item 0025), whatever its graders said.
  # $skill is empty for the base check, which asks about the old text, not whether the skill loaded.
  local kt=0 skill_args=()
  [ -n "$skill" ] && skill_args=(--skill "$skill" --prompt "$p")
  $PY scripts/eval_history.py keep-traces --result "$out/$name.json" --dest "$out" ${skill_args[@]+"${skill_args[@]}"} \
    >>"$out/$name.log" 2>&1 || kt=$?
  drop_dir "$calltmp"
  if [ "$kt" != 0 ] && [ "$kt" != 3 ] && [ -n "$skill" ] && [ -f "$out/$name.json" ]; then
    # The check itself failed, so it didn't run: `unchecked` scores every with run 0, as one it couldn't read
    # would, unless the case is exempt (eval_history.py's skill_check_exempt decides, for both). If even that
    # fails, the result goes, and the case with it: record names it missing.
    echo "eval-run: keep-traces failed (exit $kt): the skill load wasn't checked and no trace was kept" >>"$out/$name.log"
    if $PY scripts/eval_history.py unchecked --result "$out/$name.json" --prompt "$p" >>"$out/$name.log" 2>&1; then
      grep -q '"rescored"' "$out/$name.json" && kt=3 || kt=0
    else
      rm -f "$out/$name.json"; kt=3
    fi
  fi
  if [ "$kt" = 3 ]; then
    echo "  FAIL  $name   (a run never loaded the skill, or the check couldn't run; log: $out/$name.log)"
    return 1
  elif [ "$rc" = 0 ]; then
    echo "  pass  $name"
  else
    echo "  FAIL  $name   (log: $out/$name.log)"
    return 1
  fi
}
export -f run_case
export EVAL_DIR

# The staged prompt path for each repo prompt path, in a copy rooted at $1.
staged_prompts() {
  local root=$1 p; shift
  for p in "$@"; do echo "$root/$EVAL_DIR/$(basename "$(dirname "$p")")/prompt.md"; done
}

# --experiment: every arm staged first, then each run on its own copy, every case `trials` times.
# The arms' records go to evals-history together, and only when every arm produced a result: a
# half-run experiment leaves no line behind (and so doesn't lock its prereg, check_eval_edits.py).
if [ -n "$experiment" ]; then
  plan=$($PY scripts/eval_history.py prereg --skill "$skill" --id "$experiment") ||
    { echo "eval-run: experiment $experiment not run: its prereg isn't valid (above)" >&2; exit 2; }
  plan=${plan//$'\r'/}
  trials=$(echo "$plan" | sed -n 's/^trials //p')
  [ "${#cases[@]}" -gt 0 ] || { echo "eval-run: no runnable case for experiment $experiment" >&2; exit 2; }
  expected=$(for p in "${cases[@]}"; do basename "$(dirname "$p")"; done | tr '\n' ' ')
  arms=()
  sdirs=()
  while read -r _ arm file; do
    arm_file=""
    [ "$file" = "-" ] || arm_file="$root/$file"
    sdir=$(stage_skill "skills/$skill" "$arm_file") || { echo "eval-run: couldn't stage arm $arm; nothing run" >&2; exit 2; }
    arms+=("$arm")
    sdirs+=("$sdir")
  done < <(echo "$plan" | grep '^arm ')
  pending="$out/_experiment.jsonl"
  for i in "${!arms[@]}"; do
    arm=${arms[$i]}
    mkdir -p "$out/$arm"
    echo "eval-run: experiment $experiment arm $arm  ${#cases[@]} case(s) x $trials trial(s)"
    # A case failing in an arm is the experiment's data, not a failed run: the scores go to the record.
    staged_prompts "${sdirs[$i]}" "${cases[@]}" |
      xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} "$trials" none "$sandbox" "$out/$arm" "$skill" || :
    shopt -s nullglob
    aresults=("$out/$arm"/*.json)
    shopt -u nullglob
    if [ "${#aresults[@]}" -eq 0 ]; then
      echo "eval-run: arm $arm produced no result; experiment $experiment not recorded" >&2; exit 1
    fi
    $PY scripts/eval_history.py record --skill "$skill" --tree "$tree" --runs "$trials" --ablation none \
      --skipped "${skipped[*]:-}" --out "$pending" --blinded --experiment "$experiment" --arm "$arm" \
      --experiment-run "$stamp" --expected "$expected" "${aresults[@]}" ||
      { echo "eval-run: couldn't record arm $arm; experiment $experiment not recorded" >&2; exit 2; }
  done
  mkdir -p evals-history
  cat "$pending" >> "evals-history/$skill.jsonl" || { echo "eval-run: couldn't append the experiment's records" >&2; exit 2; }
  echo "eval-run: experiment $experiment recorded -> evals-history/$skill.jsonl"
  for c in ${skipped[@]+"${skipped[@]}"}; do
    echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
  done
  exit 0
fi

status=0
if [ "${#cases[@]}" -gt 0 ]; then
  sdir=$(stage_skill "skills/$skill") || { echo "eval-run: couldn't stage $skill; nothing run" >&2; exit 2; }
fi
if [ "${#plain[@]}" -gt 0 ]; then
  # The plain cases' status comes from suite-check below, after their one retry, not from this pass.
  staged_prompts "$sdir" "${plain[@]}" |
    xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} "$runs" "$ablation" "$sandbox" "$out" "$skill" || :
  pnames=()
  for p in "${plain[@]}"; do pnames+=("$(basename "$(dirname "$p")")"); done
  # One retry, with arm only, for a failing case with exactly one failed run or every run errored
  # (eval_history.py owns the rule). Boundary cases in force, the base check and experiments get none.
  retry_out=$($PY scripts/eval_history.py retry-cases --dir "$out" --runs "$runs" -- "${pnames[@]}") ||
    { echo "eval-run: couldn't list the cases to retry" >&2; exit 2; }
  retry=()
  for c in ${retry_out//$'\r'/}; do retry+=("skills/$skill/evals/$c/prompt.md"); done
  if [ "${#retry[@]}" -gt 0 ]; then
    echo "eval-run: ${#retry[@]} case(s) get one retry"
    mkdir -p "$out/retry"
    staged_prompts "$sdir" "${retry[@]}" |
      xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} 1 none "$sandbox" "$out/retry" "$skill" || :
  fi
  $PY scripts/eval_history.py suite-check --dir "$out" --runs "$runs" --retry-dir "$out/retry" -- "${pnames[@]}" || status=1
fi
if [ "${#boundary[@]}" -gt 0 ]; then
  staged_prompts "$sdir" "${boundary[@]}" |
    xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} "$bruns" "$ablation" "$sandbox" "$out" "$skill" || status=1
fi
for c in ${skipped[@]+"${skipped[@]}"}; do
  echo "  skip  $c   (needs-bash: no OS sandbox on native Windows; run under WSL2/Linux)"
done
if [ "$base_only" = 0 ]; then
  shopt -s nullglob
  results=("$out"/*.json)
  shopt -u nullglob
  $PY scripts/eval_history.py boundary-check --skill "$skill" ${base:+--base "$base"} \
    ${results[@]+"${results[@]}"} || status=1
fi

# The base check: each added or changed case, once, against the skill text at $base.
base_args=(${base:+--base "$base"})
if [ -n "$base" ]; then
  git rev-parse --verify --quiet "$base^{commit}" >/dev/null || { echo "eval-run: --base $base is not a commit" >&2; exit 2; }
  bdir="$out/base"
  mkdir -p "$bdir"
  if ! git cat-file -e "$base:skills/$skill" 2>/dev/null; then
    echo "eval-run: base check skipped: $skill doesn't exist at ${base:0:8}"
    printf '{"ok": true, "passes_on_base": [], "note": "skill new since base"}' > "$bdir/_base.json"
  else
    changed_out=$($PY scripts/eval_history.py changed-cases --skill "$skill" --base "$base") ||
      { echo "eval-run: couldn't list the cases changed since ${base:0:8}" >&2; exit 2; }
    bcases=()
    bskipped=()
    while IFS= read -r c; do
      [ -n "$c" ] || continue
      if grep -qE '^tags:.*needs-bash' "skills/$skill/evals/$c/prompt.md" && [ "$sandbox" = 0 ]; then
        bskipped+=("$c")
      else
        bcases+=("$c")
      fi
    done <<< "$changed_out"
    echo "eval-run: base check at ${base:0:8}: ${#bcases[@]} added or changed case(s)"
    if [ "${#bskipped[@]}" -gt 0 ]; then
      # Not run here, so the base check fails: a record made here can't claim a base check it skipped.
      echo "eval-run: base check can't run ${bskipped[*]} here (needs-bash); run it under WSL2/Linux" >&2
    fi
    if [ "${#bcases[@]}" -gt 0 ]; then
      # The skill folder as it was at $base, with this tree's copy of each changed case dropped in.
      btmp=$(mktemp -d)
      git archive "$base" "skills/$skill" | tar -x -C "$btmp"
      for c in "${bcases[@]}"; do
        rm -rf "$btmp/skills/$skill/evals/$c"
        cp -r "skills/$skill/evals/$c" "$btmp/skills/$skill/evals/$c"
      done
      bsdir=$(stage_skill "$btmp/skills/$skill") || { rm -rf "$btmp"; echo "eval-run: couldn't stage the base copy" >&2; exit 2; }
      rm -rf "$btmp"
      printf '%s\n' "${bcases[@]}" | sed "s|^|$bsdir/$EVAL_DIR/|; s|\$|/prompt.md|" |
        xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} 1 none "$sandbox" "$bdir" "" >/dev/null || :
      rm -rf "$(dirname "$bsdir")"
    fi
    $PY scripts/eval_history.py base-check --skill "$skill" --results "$bdir" --out "$bdir/_base.json" \
      --not-run ${bskipped[@]+"${bskipped[@]}"} -- ${bcases[@]+"${bcases[@]}"} || status=1
  fi
  base_args=(--base "$base" --base-result "$bdir/_base.json")
  [ "$base_only" = 1 ] && echo "eval-run: base result -> $bdir/_base.json"
fi

if [ "$record" = 1 ] && [ "${#cases[@]}" -gt 0 ]; then
  mkdir -p evals-history
  retry_args=()
  shopt -s nullglob
  for f in "$out"/retry/*.json; do retry_args+=(--retry-result "$f"); done
  rresults=("$out"/*.json)
  shopt -u nullglob
  if [ "${#rresults[@]}" -eq 0 ]; then
    echo "eval-run: no case produced a result; nothing recorded (logs: $out)" >&2
    status=1
  else
    # --expected: a case that ran but left no result fails the line, instead of dropping out of it.
    ran=$(for p in "${cases[@]}"; do basename "$(dirname "$p")"; done | tr '\n' ' ')
    $PY scripts/eval_history.py record --skill "$skill" --tree "$tree" --runs "$runs" \
      --ablation "$ablation" --skipped "${skipped[*]:-}" --out "evals-history/$skill.jsonl" --blinded ${base_args[@]+"${base_args[@]}"} \
      --expected "$ran" ${retry_args[@]+"${retry_args[@]}"} "${rresults[@]}" && echo "eval-run: recorded -> evals-history/$skill.jsonl"
  fi
fi

exit $status
