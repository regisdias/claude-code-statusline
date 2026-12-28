#!/usr/bin/env bash
# CCSL_VERSION in both scripts must match the latest version in CHANGELOG.md.
# It is what the update check compares against: if the two implementations
# drift, or the release stamp forgets one of them, the notice lies.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 1
# The .ps1 is checked out with CRLF (see .gitattributes), so the CR has to go
# before sed anchors with $, not after.
sh=$(tr -d '\r' < statusline-command.sh | sed -n 's/^CCSL_VERSION="\(.*\)"$/\1/p')
ps=$(tr -d '\r' < statusline-command.ps1 | sed -n "s/^\$CCSL_VERSION = '\(.*\)'$/\1/p")
log=$(sed -n 's/^## \[\([0-9][0-9.]*\)\].*/\1/p' CHANGELOG.md | head -n1)

echo "statusline-command.sh  $sh"
echo "statusline-command.ps1 $ps"
echo "CHANGELOG.md           $log"

[ -n "$sh" ] && [ -n "$ps" ] && [ -n "$log" ] || { echo "could not read one of the versions" >&2; exit 1; }
[ "$sh" = "$ps" ] || { echo "the two implementations disagree" >&2; exit 1; }
[ "$sh" = "$log" ] || { echo "the scripts do not match the latest CHANGELOG version" >&2; exit 1; }
echo ok
