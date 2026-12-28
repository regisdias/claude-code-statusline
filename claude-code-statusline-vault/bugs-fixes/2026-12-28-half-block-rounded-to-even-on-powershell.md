---
type: bug-fix
date: 2026-12-28
---

# A bar on exactly half a block came out one block short on PowerShell

Issue #53, found by the first CI run of `scripts/test-render.sh` ([[../decisions/one-validation-command]]).

## Symptom

At 85%, the shell drew `[█████████░]` and the PowerShell side `[████████░░]` — the colour was red on
both, only the fill differed. Same at 5%, 25%, 45%, 65%: every value that lands exactly on half a block
with an even integer part.

## Cause

The shell fills with awk's `int(x + 0.5)`, half up. `Get-Bar` used `[Math]::Round`, which in .NET rounds
**half to even** by default: 8.5 → 8. `scripts/test.sh` never caught it because no reference payload
lands on a half block — 33, 41, 62, 78… — and without `pwsh` locally it compared nothing anyway.

## Fix

`Get-Bar` uses `[Math]::Floor(x + 0.5)`, the same arithmetic as the shell.

## Same kind elsewhere

`Get-Rounded` (percentages and tokens) and the cost (`[Math]::Round(x, 2)`) also round half to even —
but so does the shell side there, because C's `printf "%.0f"` / `"%.2f"` is half to even on the binary
value. They agree; nothing to change. Only the bar used awk's `+ 0.5`.

## Guard

`scripts/test-render.sh` has fill cases on purpose at 5, 15, 25 and 45, and the colour cases at 85, run
against both implementations in CI.
