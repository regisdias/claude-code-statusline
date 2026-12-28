---
type: Added
---
- **One validation command, `bash scripts/validate.sh`, run by the pre-push hook**
  ([#53](https://github.com/regisdias/claude-code-statusline/issues/53)). It runs what CI runs locally —
  lint, versions, changelog, both test suites, README images — and reports a missing tool as skipped,
  never as passed. The new `scripts/test-render.sh` checks what the bar shows against the expected text:
  colour thresholds, bar fill, percentages, tokens, cost, the reset clock and missing fields. The test
  scripts and the installer no longer pipe into `grep -q` under `pipefail`, which could fail at random.
  Nothing changes in the bar itself.
