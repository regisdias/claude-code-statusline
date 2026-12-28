---
type: pending
status: resolved
date: 2026-12-28
code: CCS-7
---

# One validation command and a pre-push hook

The maintainer decided on 2026-12-28 that the project needs a real validation command, covering what the
bar calculates and shows, and a pre-push hook that runs it. Until then, without `pwsh`,
`scripts/test.sh` only proved that the reference payloads printed *something*.

## Resolution

Resolved on 2026-12-28 on `ci/53-validate`
([#53](https://github.com/regisdias/claude-code-statusline/issues/53)), stacked on
`ci/52-changelog-fragments` and merged into `develop` with it:

- `scripts/validate.sh` — the single command; `.claude/testador.json` points the maintainer's test
  runner at it;
- `scripts/test-render.sh` — what the bar shows, against the expected text;
- `scripts/check-versions.sh` — the version check, now shared by CI and the command;
- `.githooks/pre-push` runs `validate.sh`, skipping pushes that only touch documentation;
- a latent flaky-test cause fixed on the way: [[../../bugs-fixes/2026-12-28-grep-q-race-under-pipefail]];
- the first CI run of the new suite caught a real divergence, also fixed: at 85% the PowerShell side
  drew one block less ([[../../bugs-fixes/2026-12-28-half-block-rounded-to-even-on-powershell]]).

Reasoning in [[../../decisions/one-validation-command]]. Nothing goes to `stg` or `main` until the
maintainer asks.

Landed in `develop` on 2026-12-28 (merge `3bf6f5c`) through the test runner, validated with `bash scripts/validate.sh`. Not yet in a release: next stop is `stg` when the maintainer asks.
