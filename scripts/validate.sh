#!/usr/bin/env bash
# The whole local check, in one command: what CI runs, minus what needs the
# network or another operating system.
#
#   bash scripts/validate.sh
#
# Runs the lint, the version check, the changelog check, both test suites and
# the README image check. A tool that is missing (shellcheck, pwsh) is reported
# as skipped, never as passed; CI runs the full set on every pull request.
# The pre-push hook in .githooks/ runs this.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 1

failed=""
skipped=""
step() {
    local name=$1 out
    shift
    if out=$("$@" 2>&1); then
        echo "ok     $name"
    else
        echo "FAIL   $name"
        printf '%s\n' "$out" | tail -n 25 | sed 's/^/       /'
        failed="$failed $name"
    fi
}
skip() { echo "skip   $1 — $2"; skipped="$skipped $1"; }

py=$(command -v python3 || command -v python || true)

if command -v shellcheck >/dev/null 2>&1; then
    step shellcheck shellcheck --severity=warning statusline-command.sh install.sh \
        hooks/ccsl-update-check.sh .githooks/pre-push scripts/*.sh
else
    skip shellcheck "not installed"
fi

if command -v pwsh >/dev/null 2>&1 && pwsh -NoProfile -Command 'Get-Module -ListAvailable PSScriptAnalyzer' 2>/dev/null | grep -q PSScriptAnalyzer; then
    step psscriptanalyzer pwsh -NoProfile -Command '
        $a = @("statusline-command.ps1", "hooks/ccsl-update-check.ps1") | ForEach-Object { Invoke-ScriptAnalyzer -Path $_ -Severity Error,Warning }
        if ($a) { $a | Format-Table -AutoSize | Out-String | Write-Host; exit 1 }'
else
    skip psscriptanalyzer "pwsh or PSScriptAnalyzer not installed"
fi

step versions bash scripts/check-versions.sh

if [ -n "$py" ]; then
    step changelog "$py" scripts/changelog.py check
    step changelog-tests "$py" scripts/test-changelog.py
else
    skip changelog "python3 not installed"
fi

step parity bash scripts/test.sh
step render bash scripts/test-render.sh

if [ -n "$py" ]; then
    step images "$py" scripts/generate-svg.py --check
else
    skip images "python3 not installed"
fi

command -v pwsh >/dev/null 2>&1 || skip powershell-side "pwsh not installed: parity and render checked the shell side only"

echo
if [ -n "$failed" ]; then
    echo "validate: FAILED:$failed" >&2
    exit 1
fi
if [ -n "$skipped" ]; then
    echo "validate: passed, with skipped:$skipped (CI runs them)"
else
    echo "validate: passed"
fi
