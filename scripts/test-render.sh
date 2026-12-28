#!/usr/bin/env bash
# What the bar shows, asserted against the expected text.
#
# scripts/test.sh proves the two implementations agree with each other; this
# proves they agree with what the bar is supposed to say: the colour for each
# threshold, how full each bar is, the token, percentage and cost formatting,
# the reset clock, and which segments disappear when a field is missing.
# Without `pwsh` it checks the shell side only and says so.
#
#   bash scripts/test-render.sh
#
# Expected strings are written in a readable form: colours as <g> <y> <r> <0>,
# █ as #, ░ as ., the separator │ as |, and · as *.
set -uo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
shell="$root/statusline-command.sh"
ps1="$root/statusline-command.ps1"
payloads="$root/scripts/payloads"

command -v jq >/dev/null 2>&1 || { echo "jq not found" >&2; exit 1; }
has_pwsh=0
command -v pwsh >/dev/null 2>&1 && has_pwsh=1

tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT

# Same isolation as test.sh: no real settings.json, one line, a fixed clock zone
mkdir -p "$tmpdir/config"
export CLAUDE_CONFIG_DIR="$tmpdir/config" COLUMNS=999 TZ=UTC

failures=0
checks=0

readable() {
    sed -e $'s/\x1b\\[32m/<g>/g' -e $'s/\x1b\\[33m/<y>/g' -e $'s/\x1b\\[31m/<r>/g' -e $'s/\x1b\\[0m/<0>/g' \
        -e 's/█/#/g' -e 's/░/./g' -e 's/│/|/g' -e 's/·/*/g'
}

# Render a payload file with one implementation, in the readable form
render() {
    if [ "$1" = sh ]; then
        bash "$shell" < "$2" 2>/dev/null | readable
    else
        pwsh -NoProfile -File "$ps1" < "$2" 2>/dev/null | readable
    fi
}

check() {
    local name=$1 payload=$2 expected=$3 impl got ok=1
    for impl in sh ps1; do
        [ "$impl" = ps1 ] && [ "$has_pwsh" = 0 ] && continue
        checks=$((checks + 1))
        got=$(render "$impl" "$payload")
        if [ "$got" != "$expected" ]; then
            echo "FAIL  $name ($impl)" >&2
            echo "  expected: $expected" >&2
            echo "  got:      $got" >&2
            failures=$((failures + 1))
            ok=0
        fi
    done
    [ "$ok" = 1 ] && echo "ok     $name"
}

# A case built from a jq filter applied to a base payload
case_jq() {
    local name=$1 base=$2 filter=$3 expected=$4 payload
    payload="$tmpdir/$(printf '%s' "$name" | tr '/ ' '__').json"
    jq "$filter" "$payloads/$base.json" > "$payload"
    check "$name" "$payload" "$expected"
}

# Only the context segment: the model and ctx, nothing else
ctx_only='del(.rate_limits) | del(.cost)'

# ---------------------------------------------------------------------------
# 1. The reference payloads, whole
# ---------------------------------------------------------------------------
check "payload/green" "$payloads/green.json" \
    "Opus 5 (1M context)  |  ctx <g>[###.......]<0> 330k/1000k 33%  |  5h <g>[####......]<0> 41% * resets 12/09 09:20  |  week <g>[#.........]<0> 11% * 18/09 08:00  |  session \$12.35"
check "payload/yellow" "$payloads/yellow.json" \
    "Sonnet 5  |  ctx <y>[######....]<0> 124k/200k 62%  |  5h <y>[########..]<0> 78% * resets 12/09 09:20  |  week <g>[###.......]<0> 34% * 18/09 08:00  |  session \$4.70"
check "payload/red" "$payloads/red.json" \
    "Opus 5  |  ctx <r>[#########.]<0> 182k/200k 91%  |  5h <r>[##########]<0> 96% * resets 12/09 09:20  |  week <r>[#########.]<0> 88% * 18/09 08:00  |  session \$58.91"
check "payload/no-limits" "$payloads/no-limits.json" \
    "Sonnet 5  |  ctx <y>[#######...]<0> 144k/200k 72%  |  session \$3.20"
check "payload/empty" "$payloads/empty.json" "Claude  waiting..."
check "payload/invalid" "$payloads/invalid.json" "Claude  waiting..."

# ---------------------------------------------------------------------------
# 2. Colour thresholds: green below 60, yellow below 85, red from 85
# ---------------------------------------------------------------------------
for c in "0 g ..........  0%" "59 g ######.... 59%" "60 y ######.... 60%" \
         "84 y ########.. 84%" "85 r #########. 85%" "100 r ########## 100%"; do
    set -- $c
    case_jq "colour/ctx-$1" yellow "$ctx_only | .context_window.used_percentage = $1" \
        "Sonnet 5  |  ctx <$2>[$3]<0> 124k/200k $4"
done

# The same thresholds drive the plan limits, each window on its own
case_jq "colour/5h-red-week-yellow" yellow \
    '.rate_limits.five_hour.used_percentage = 85 | .rate_limits.seven_day.used_percentage = 60 | del(.cost) | del(.context_window)' \
    "Sonnet 5  waiting...  |  5h <r>[#########.]<0> 85% * resets 12/09 09:20  |  week <y>[######....]<0> 60% * 18/09 08:00"

# ---------------------------------------------------------------------------
# 3. How full the bar is: ten blocks, rounded, never more than ten
# ---------------------------------------------------------------------------
# 5, 15, 25... land exactly on half a block: both round half up, never half to even
for c in "4 .........." "5 #........." "6 #........." "14 #........." "15 ##........" "25 ###......." "45 #####....." "16 ##........" "94 #########." "96 ##########"; do
    set -- $c
    case_jq "fill/$1" yellow "$ctx_only | .context_window.used_percentage = $1" \
        "Sonnet 5  |  ctx <$( [ "$1" -ge 85 ] && echo r || { [ "$1" -ge 60 ] && echo y || echo g; })>[$2]<0> 124k/200k $1%"
done
case_jq "fill/over-100-capped" yellow "$ctx_only | .context_window.used_percentage = 130" \
    "Sonnet 5  |  ctx <r>[##########]<0> 124k/200k 130%"

# ---------------------------------------------------------------------------
# 4. Numbers: percentages, tokens and cost
# ---------------------------------------------------------------------------
case_jq "number/fractional-percentage" yellow "$ctx_only | .context_window.used_percentage = 61.7" \
    "Sonnet 5  |  ctx <y>[######....]<0> 124k/200k 62%"
case_jq "number/tokens-thousands" yellow "$ctx_only | .context_window.current_usage.input_tokens = 7400 | .context_window.context_window_size = 1000000" \
    "Sonnet 5  |  ctx <y>[######....]<0> 7k/1000k 62%"
case_jq "number/cost-rounded" yellow 'del(.rate_limits) | del(.context_window) | .cost.total_cost_usd = 12.3456' \
    "Sonnet 5  waiting...  |  session \$12.35"
case_jq "number/cost-cents" yellow 'del(.rate_limits) | del(.context_window) | .cost.total_cost_usd = 0.04' \
    "Sonnet 5  waiting...  |  session \$0.04"
case_jq "number/cost-zero-hidden" yellow "del(.rate_limits) | .cost.total_cost_usd = 0" \
    "Sonnet 5  |  ctx <y>[######....]<0> 124k/200k 62%"

# ---------------------------------------------------------------------------
# 5. Missing fields: the segment goes, the bar stays
# ---------------------------------------------------------------------------
case_jq "missing/model-name" yellow "$ctx_only | del(.model)" \
    "Claude  |  ctx <y>[######....]<0> 124k/200k 62%"
case_jq "missing/week-only" yellow 'del(.rate_limits.seven_day) | del(.cost)' \
    "Sonnet 5  |  ctx <y>[######....]<0> 124k/200k 62%  |  5h <y>[########..]<0> 78% * resets 12/09 09:20"
case_jq "missing/5h-only" yellow 'del(.rate_limits.five_hour) | del(.cost)' \
    "Sonnet 5  |  ctx <y>[######....]<0> 124k/200k 62%  |  week <g>[###.......]<0> 34% * 18/09 08:00"

# ---------------------------------------------------------------------------
# 6. The reset clock: the time alone today, day and time otherwise
# ---------------------------------------------------------------------------
# 00:01 UTC today has always already happened, so the pace projection, which
# only looks forward, stays silent.
today=$(( $(date +%s) / 86400 * 86400 + 60 ))
case_jq "reset/today-time-only" yellow \
    "del(.context_window) | del(.cost) | del(.rate_limits.seven_day) | .rate_limits.five_hour.resets_at = $today" \
    "Sonnet 5  waiting...  |  5h <y>[########..]<0> 78% * resets 00:01"

if [ "$has_pwsh" = 0 ]; then
    echo "note   PowerShell skipped (pwsh missing): shell side only"
fi
if [ "$failures" -gt 0 ]; then
    echo "$failures of $checks check(s) failed" >&2
    exit 1
fi
echo "all good ($checks checks)"
