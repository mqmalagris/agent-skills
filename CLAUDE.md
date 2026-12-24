# agent-skills: rules for changes

Promoted from repeat review findings (each class seen in two separate reviews).

- A review gate must not be satisfiable by the reviewed agent's own output (a stated reason, a plan edit it committed, commit order); route anything only the agent can vouch for to the user.
- Write each eval grader so a wrong output fails it: check content, not just that a heading or keyword exists, and probe every regex against a near-miss before committing.
- When a skill reads or measures a diff, name the exact git command for the target it reviews (`--staged`, the merge-base range, untracked files), never a bare `git diff`.
- State a policy only in the skill that owns it; other skills name that skill instead of describing its behavior.
- When a change adds or edits a condition for when something runs or skips, search every file that states that condition and make them agree.
- When rewriting a section, list each instruction the old text gave and keep, move or drop each one on purpose.
- When a step picks a commit to tag, blame or cite, say which commit it must be and check the file at that commit shows what the step claims.
- Every case a plan decides (an Edge Cases row marked handle or won't) or a rule states gets a test, or a lint example, that fails without it, before review.

## Checks

Run these before committing (review-pass stage 0 picks them up): `python3 scripts/validate_repo.py`, `python3 -m unittest discover -s scripts/tests` and `python3 scripts/check_eval_edits.py`. On Windows, run them in WSL from the repo root, naming a distro that has python3 (the default one may not): `wsl.exe -d Ubuntu -e python3 scripts/validate_repo.py`, `wsl.exe -d Ubuntu -e python3 -m unittest discover -s scripts/tests` and `wsl.exe -d Ubuntu -e python3 scripts/check_eval_edits.py`. `check_eval_edits.py` lists eval inputs edited after they existed, and skills added to validate_repo.py's worker-brief exempt list, and exits 1 when it lists any: only the user can clear that list, since the agent that made an edit can't vouch for it. It reads git, and WSL's git can't open a linked worktree that Windows git created (its `.git` file names a `C:/` path), so in such a worktree run it natively with a python 3 (`uv run --no-project python scripts/check_eval_edits.py`); exit 2 means it couldn't check. Natively, `test_release` skips, since its fake `gh` is a POSIX script. The skills' eval suites are not part of this: the pre-push hook and publish-skill gate on them.
