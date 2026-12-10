#!/bin/sh
# Prints the CHANGELOG.md section of one version (the "## <version> — <date>" heading's body, without the heading),
# for the release page. Exits 1 when the changelog has no such section.
#
#   sh .github/scripts/release-notes.sh 1.0.10 > notes.md
set -eu
[ $# -eq 1 ] || { echo "usage: release-notes.sh VERSION" >&2; exit 2; }
awk -v v="$1" '
    /^## / { if (found) exit; if ($2 == v) { found = 1; next } }
    found  { print }
    END    { exit !found }
' "$(dirname "$0")/../../CHANGELOG.md"
