# Eval history

One JSON line per recorded eval run, one file per skill. This is the trend: whether a skill got better or worse across versions, and whether it still beats the no-skill baseline.

```bash
py -3 scripts/eval_history.py trend              # every skill (python3 on Linux/macOS)
py -3 scripts/eval_history.py trend grill-me     # one skill
```

## How lines get here

- **`/publish-skill`** records one automatically before it commits: it runs the skill's suite on your Claude login and commits the line with the skill change. A suite below 0.8 aborts the publish (`--skip-evals` to override).
- **Either way,** a failing case that missed once gets one retry in the same run (see Retries).
- **By hand:** `bash scripts/eval-run.sh <skill> --record [--runs 3] [--baseline] [--base <ref>]`, then commit the file with the change it measured. A suite run another way (in chunks, say) gets its base check from `eval-run.sh <skill> --base <ref> --base-only`, whose result goes to `eval_history.py record --blinded --base <ref> --base-result <file>` (`--blinded` because eval-run.sh always runs from a staged copy).

The pre-push hook reads these files too: a skill whose pushed content (the `tree` hash) already has a passing line is not re-run. When the push adds or changes eval cases, the line must also have run the base check (`eval-run.sh --base`) against a base that reaches back to the commit the branch started from. When it changes the skill text (any file of the skill outside `evals/`), the line's boundary check must have compared that text with such a base, or treated it as changed. `eval_history.py covered` decides both.

## Boundary cases

A case tagged `boundary:AC-<n>` sits on one side of a rule that other cases pin from the other side (the rule's examples and counter-examples). One lucky run can carry a rule that reads both ways, so when the skill text changed since `--base`, or with no `--base`, `eval-run.sh` runs each boundary case at least 3 times and the line passes only if every one of those runs scores 0.8 or more. Rechecks merged into one line add runs; they never replace a failed one. A run that errored (the runner's own failure, so the agent never ran) counts as not run, for every case: its score stays out of the case's mean, it doesn't count toward a boundary case's 3, and a case whose every run errored has no mean and fails the line. `eval_history.py` owns the rule, and `validate_repo.py` rejects a `boundary` tag with no AC id. Tag a set when one of its cases has misjudged in a past record.

## Retries

A suite run misses now and then on unchanged skill text (one review-pass run in 2.5% of case-runs over nine full runs), so a line that needed every case to pass in one run was mostly luck. `eval-run.sh` gives a failing case one retry, in the same call and with only the skill's arm, when exactly one of its runs failed or every run errored; a case that already passes on its mean gets none, since a low retry score could only pull it down. The retry's result goes to `retry/` in the run's results folder, with its kept trace if it failed. The case passes the line when the retry scores 0.8 or more; its `with` stays the mean of every run, the failed one included, so the trend still shows the miss, and the line marks it `retried` with the retry's `retry_score`. A case with two or more failed runs gets no retry and fails, and so does a case that came back with fewer runs than `--runs` asked for (the runner stopped early): what didn't run never counts as passed. Boundary cases on changed skill text keep their every-run rule and get no retry; neither does the base check or an experiment arm. A case retried on this line and on the skill's previous non-experiment line gets `retried on 2 lines in a row: steady this case` from `record` and `trend`: the line still passes, but that case is the one to make steadier. `eval_history.py` owns the rule (`retry-cases`, `suite-check`, `record`).

## Judge model

The llm graders run on the harness's default judge model. A case whose grader that judge can't call steadily can name a stronger one with a `judge:<alias>` tag (`haiku`, `sonnet` or `opus`): `eval-run.sh` passes it as `--judge-model` on every run of that case, the line stores it as the case's `judge`, and `trend` notes `judge changed: <case>` when a case's judge differs from the one on the last line of the same kind that ran it, so a score that moved with the judge isn't read as the skill changing. `validate_repo.py` fails any other alias, a misspelt judge tag (`Judge:sonnet`, `judges:sonnet`) and a case with more than one judge tag. Tag a case only after the default judge has misjudged identical saved replies, and keep a near-miss that must fail under the new judge too: a stronger judge can also be a more lenient one.

## Kept traces

The runner deletes each run's trace when the run ends, so a failure would otherwise be read from the final reply alone. `eval-run.sh` runs every case with `--keep-temp` and copies the trace of each run that scored below 0.8, or errored, next to the case's JSON in the run's results folder, as `<case>.<arm>-run<N>.trace.jsonl` (the base check's under `base/`, an experiment arm's under its arm folder). A run that passed keeps none, a failed run whose trace is missing is named in the case's `.log`, and every folder the runner kept is removed after its call, read-only scaffolds included. Results folders are gitignored: the traces stay on the machine that ran them.

## Skill load

A run that never loads the skill under test proves nothing about the skill's text, even when its graders pass it: a prompt that spells out the steps gets the right answer from memory. So before keeping traces, `eval-run.sh` reads each `with` run's trace, and a run with no `Skill` tool call naming the skill under test (the staged copy's `<skill>:<skill>`, or the bare `<skill>`) whose result came back without an error, and no read of the staged copy's `SKILL.md`, scores 0, is counted under the case's `skill_not_loaded`, and keeps its trace like any failed run; the case's line in the run's output says the skill never loaded. A read counts when it targets the staged copy, the plugin the trace's init event names for the skill as its inline entry (an installed copy with the same name is never it): a Read of exactly `<plugin>/SKILL.md`, or a Bash command that is, as a whole, one `cat`, `head` or `tail` (numeric options only) of that file, named by its absolute path, or as `SKILL.md` or `./SKILL.md` after `cd <plugin> &&`, the plugin named by its absolute path, with no `..` in either path. Any other Bash command counts for nothing, a compound one that really read the file included (`cd <plugin>; cat SKILL.md references/ledger.md`, or a `grep` piped to `head`): shell can reach another copy of the skill, or print text the agent typed, in more ways than a check can follow, so such a run scores 0, which is the safe side to be wrong on. The check doesn't follow the shell's folder from one call to the next. Paths are compared with forward slashes and a lower-case drive letter, `/c/...` read as `c:/...`; Git Bash's `/tmp`, which maps to a Windows folder the trace doesn't name, isn't matched, so on native Windows a Bash read through `/tmp` doesn't count (review-pass and every needs-bash suite run in WSL). And its output has to hold a line of that file's body (30 characters or more, frontmatter left out), read from the staged file when the check runs. So a section read with an offset or `head -n` counts, while `ls`, `test -f`, a missing file, a frontmatter-only read, another copy of the skill (installed, or the repo's own) and a read of only its `references/` count for nothing. With no plugin named in the trace, or no staged file to compare against, only a `Skill` call counts. A run with no readable trace (no file, or nothing in it that parses), or whose check crashed, scores 0 too, counted under `skill_not_checked`: a check that couldn't run never passes. The rescored result file says so in its `rescored` field. The skill's name reaches the check as an argument, never through the environment the agent under test inherits. Cases tagged `trigger`, which test whether the skill loads at all (including a case where not loading it is the right answer), are exempt, and `check_eval_edits.py` lists every case that gains the tag, a new one included, for the user to confirm. The `without` arm and the base check are exempt too: the base check asks whether a changed case can fail on the old text, and a run there that answers from memory still passes on it. With no `claude` on PATH, `eval-run.sh` exits 2 before running any case; under WSL, run it through a login shell (`bash -lc`) so `~/.local/bin` is on PATH.

## Reading a line

| Field | Meaning |
|---|---|
| `tree` | git tree hash of `skills/<name>/` as committed, so a line maps to exact content |
| `runs`, `ablation` | runs per case; `with-without` means a no-skill baseline arm ran too |
| `cases.<name>.with` / `.without` | mean score per case with and without the skill, over the runs that didn't error |
| `cases.<name>.runs`, `.failed_runs`, `.errors` | how many runs the case had in this line, how many the agent finished below 0.8, and how many errored (the runner failed, so the agent never ran) |
| `cases.<name>.skill_not_loaded`, `.skill_not_checked` | how many of its `with` runs never loaded the skill, and how many had no readable trace, each scored 0 (see Skill load) |
| `cases.<name>.retried`, `.retry_score` | the case got its one retry (see Retries), and what the retry scored (null when it errored); `runs` and `with` include the retry |
| `cases.<name>.judge` | the judge model the case's `judge:` tag named; absent means the harness default |
| `boundary` | the boundary check: its `base`, whether the skill text counted as changed (`text_changed`), each boundary case's AC id, and the cases `short` of 3 runs or with a `failed` run |
| `mean_delta` | what the skill adds over the bare model (only with a baseline) |
| `skipped` | `needs-bash` cases that could not run on that machine (native Windows) |
| `missing` | cases `eval-run.sh` ran that left no result file (the runner crashed, or the skill-load check couldn't rescore it); the line fails |
| `base`, `base_checked`, `passes_on_base` | with `--base`: the commit the added or changed cases also ran against, and which of them pass there (each carries the `passes-on-base` tag) |

Compare like with like: a 1-run line is a smoke check, a 3-run line with a baseline is the one to quote. Scores come from runs on the recording machine's model, so `claude` (the CLI version) is recorded as well.
