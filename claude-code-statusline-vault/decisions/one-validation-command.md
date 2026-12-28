---
type: decision
date: 2026-12-28
---

# One validation command

## Decision

`bash scripts/validate.sh` is the whole local check, and the versioned pre-push hook
(`git config core.hooksPath .githooks`) runs it. It runs what CI runs, minus what needs the network
(`scripts/test-installer.sh`) or another operating system (Windows PowerShell 5.1).

## Why

- `scripts/test.sh` proves the two implementations agree **with each other**. Without `pwsh` — the usual
  case on a Mac — that reduced to "the shell side printed something": a wrong threshold or a broken cost
  format passed. `scripts/test-render.sh` pins what the bar is **supposed to say**, for both
  implementations when `pwsh` exists.
- A missing tool is reported as **skipped**, never as passed. A green local run with skips is not a
  green CI run.
- The version check moved from inline YAML to `scripts/check-versions.sh`, so CI and the command cannot
  drift.

## How the expected text is written

Readable, not raw bytes: colours as `<g> <y> <r> <0>`, `█` as `#`, `░` as `.`, `│` as `|`, `·` as `*`.
`TZ=UTC` pins the reset clock. The reset dates in the reference payloads are in the past on purpose: the
pace projection only looks forward, so it stays silent and the expected text never changes with the
date. The pace projection itself is tested relative to `now`, in `scripts/test.sh`.

## Consequences

- A change to the format updates the expected text in `scripts/test-render.sh` in the same commit.
- A push that only touches `*.md` or the vault skips the hook; `CHANGELOG.md` and `changelog.d/` do not
  count as documentation, they have a check of their own.

Related: [[changelog-fragments]], [[ci-on-push-and-pull-request]], [[../guides/testing-locally]].
