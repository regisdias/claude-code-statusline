---
type: bug-fix
date: 2026-12-28
---

# `grep -q` in a pipe under `pipefail` could fail at random

Found while building [[../decisions/one-validation-command]].

## Symptom

None seen yet — shellcheck 0.12 flags it (SC2337); the 0.9/0.10 on the CI runners does not.

## Cause

`grep -q` exits at the first match. If the command feeding it is still writing, it gets `SIGPIPE`, and
under `set -o pipefail` the whole pipeline then counts as failed even though the match was found. An
assertion could fail, or an installer check could refuse a good download, by timing alone.

## Fix

Feed `grep -q` from a here-string (`grep -q X <<< "$out"`) instead of a pipe: ten places in
`scripts/test.sh` and `scripts/test-installer.sh`. In `install.sh`, the shebang check reads the first
line with `read` and matches it with `case`.

## Same kind elsewhere

`statusline-command.sh` and `hooks/ccsl-update-check.sh` have no such pipe. `.githooks/pre-push` and
`scripts/validate.sh` do pipe into `grep -q`, but they do not set `pipefail`, so the exit status is
grep's alone.

## Guard

`scripts/validate.sh` runs shellcheck over every shell script, so a newer shellcheck on a contributor's
machine catches it before a push even where CI's older one would not.
