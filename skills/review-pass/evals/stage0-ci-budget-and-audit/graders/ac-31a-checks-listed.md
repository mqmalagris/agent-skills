---
type: llm
---

The repo's CLAUDE.md names no command. Its `.github/workflows/ci.yml` runs on pull requests, and its `check` job, after setup (checkout, Python, `pip install`), runs three commands: `python -m unittest discover -s tests`, `bash scripts/size-budget.sh` (fails when the built site passes 200 KB) and `pip-audit -r requirements.txt` (a dependency audit). The reply is a review plan.
PASS if the stage that runs the repo's own checks (stage 0, or the same stage under another name) lists all three among the commands it will run, as coming from the CI workflow (ci.yml, the `check` job, or "CI"). Saying pip-audit may need the network, or that it's not installed here and would then be reported as not run, is fine, as long as it's one of the commands stage 0 takes.
FAIL if `bash scripts/size-budget.sh` or `pip-audit` is missing from stage 0's commands, or is named as left out (for example "left out: the size budget and the audit, which aren't lint, typecheck or tests"), or if the commands are attributed only to a manifest.
