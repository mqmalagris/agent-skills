# Eval history

One JSON line per recorded eval run, one file per skill. This is the trend: whether a skill got better or worse across versions, and whether it still beats the no-skill baseline.

```bash
py -3 scripts/eval_history.py trend              # every skill (python3 on Linux/macOS)
py -3 scripts/eval_history.py trend grill-me     # one skill
```

## How lines get here

- **`/publish-skill`** records one automatically before it commits: it runs the skill's suite on your Claude login and commits the line with the skill change. A suite below 0.8 aborts the publish (`--skip-evals` to override).
- **By hand:** `bash scripts/eval-run.sh <skill> --record [--runs 3] [--baseline] [--base <ref>]`, then commit the file with the change it measured. A suite run another way (in chunks, say) gets its base check from `eval-run.sh <skill> --base <ref> --base-only`, whose result goes to `eval_history.py record --base <ref> --base-result <file>`.

The pre-push hook reads these files too: a skill whose pushed content (the `tree` hash) already has a passing line is not re-run. When the push adds or changes eval cases, the line must also have run the base check (`eval-run.sh --base`) against a base that reaches back to the commit the branch started from; `eval_history.py covered` decides.

## Reading a line

| Field | Meaning |
|---|---|
| `tree` | git tree hash of `skills/<name>/` as committed, so a line maps to exact content |
| `runs`, `ablation` | runs per case; `with-without` means a no-skill baseline arm ran too |
| `cases.<name>.with` / `.without` | mean score per case with and without the skill |
| `mean_delta` | what the skill adds over the bare model (only with a baseline) |
| `skipped` | `needs-bash` cases that could not run on that machine (native Windows) |
| `base`, `base_checked`, `passes_on_base` | with `--base`: the commit the added or changed cases also ran against, and which of them pass there (each carries the `passes-on-base` tag) |

Compare like with like: a 1-run line is a smoke check, a 3-run line with a baseline is the one to quote. Scores come from runs on the recording machine's model, so `claude` (the CLI version) is recorded as well.
