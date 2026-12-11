#!/bin/sh
# Tag v<version> setzen, nachdem der Release-Ablauf gebaut, geprüft und signiert hat (E38), Job mit
# „permissions: contents: write“:   gemeinsam/release/tag-setzen.sh <version>
# Tags setzt nur der Release-Ablauf – nie von Hand, nie aus einer Agenten-Sitzung.
set -eu
v="${1:?Aufruf: tag-setzen.sh <version>}"
echo "$v" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || { echo "Ungültige Version $v" >&2; exit 2; }
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
  tag -a "v$v" -m "Version $v" "${GITHUB_SHA:?}"
git push origin "refs/tags/v$v"
echo "Tag v$v gesetzt" >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
