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
#
# $EVAL_PAR cases run at once (default 4).
# Exit 0 when every runnable case scores >= 0.8 (and the base check holds), 1 otherwise.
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
par=${EVAL_PAR:-4}
while [ $# -gt 0 ]; do
  case $1 in
    --record)   record=1 ;;
    --runs)     runs=$2; shift ;;
    --baseline) ablation=with-without ;;
    --base)     base=$2; shift ;;
    --base-only) base_only=1 ;;
    *) echo "eval-run: unknown option $1" >&2; exit 2 ;;
  esac
  shift
done

[ -d "skills/$skill/evals" ] || { echo "eval-run: $skill has no evals/, nothing to run"; exit 0; }

# python 3 (this repo's Windows machines may have python 2 first on PATH)
PY=""
for c in python3 python "py -3"; do
  if $c -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)' >/dev/null 2>&1; then PY=$c; break; fi
done
[ -n "$PY" ] || { echo "eval-run: python 3 not found" >&2; exit 2; }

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
  local p=$1 runs=$2 ablation=$3 sandbox=$4 out=$5
  local name; name=$(basename "$(dirname "$p")")
  local tools=(Write)
  [ "$sandbox" = 1 ] && tools+=(Bash)
  # --scaffold: fixture scripts are this repo's own code.
  if claude plugin eval "$p" --runs "$runs" --ablation "$ablation" --no-publish --trust-plugin \
       --threshold 0.8 --scaffold --allow-tools "${tools[@]}" --json "$out/$name.json" \
       >"$out/$name.log" 2>&1; then
    echo "  pass  $name"
  else
    echo "  FAIL  $name   (log: $out/$name.log)"
    return 1
  fi
}
export -f run_case

status=0
if [ "${#plain[@]}" -gt 0 ]; then
  printf '%s\n' "${plain[@]}" |
    xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} "$runs" "$ablation" "$sandbox" "$out" || status=1
fi
if [ "${#boundary[@]}" -gt 0 ]; then
  printf '%s\n' "${boundary[@]}" |
    xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} "$bruns" "$ablation" "$sandbox" "$out" || status=1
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
      printf '%s\n' "${bcases[@]}" | sed "s|^|$btmp/skills/$skill/evals/|; s|\$|/prompt.md|" |
        xargs -P "$par" -I{} bash -c 'run_case "$@"' _ {} 1 none "$sandbox" "$bdir" >/dev/null || :
      rm -rf "$btmp"
    fi
    $PY scripts/eval_history.py base-check --skill "$skill" --results "$bdir" --out "$bdir/_base.json" \
      --not-run ${bskipped[@]+"${bskipped[@]}"} -- ${bcases[@]+"${bcases[@]}"} || status=1
  fi
  base_args=(--base "$base" --base-result "$bdir/_base.json")
  [ "$base_only" = 1 ] && echo "eval-run: base result -> $bdir/_base.json"
fi

if [ "$record" = 1 ] && [ "${#cases[@]}" -gt 0 ]; then
  mkdir -p evals-history
  $PY scripts/eval_history.py record --skill "$skill" --tree "$tree" --runs "$runs" \
    --ablation "$ablation" --skipped "${skipped[*]:-}" --out "evals-history/$skill.jsonl" ${base_args[@]+"${base_args[@]}"} \
    "$out"/*.json && echo "eval-run: recorded -> evals-history/$skill.jsonl"
fi

exit $status
