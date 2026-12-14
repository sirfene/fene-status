#!/bin/sh
# Tag v<version> setzen, nachdem der Release-Ablauf gebaut, geprüft und signiert hat (E38), Job mit
# „permissions: contents: write“:   gemeinsam/release/tag-setzen.sh <version>
# Tags setzt nur der Release-Ablauf – nie von Hand, nie aus einer Agenten-Sitzung.
# Fassung 33: die Nachricht des Tags nennt die signierten Images samt Digest (aus signieren.sh, gleicher Job).
set -eu
digests="${FENE_DIGESTS:-${RUNNER_TEMP:-/tmp}/fene-digests}"
v="${1:?Aufruf: tag-setzen.sh <version>}"
echo "$v" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || { echo "Ungültige Version $v" >&2; exit 2; }
msg="${RUNNER_TEMP:-/tmp}/fene-tag.$$"
{ echo "Version $v"; if [ -s "$digests" ]; then echo; echo "Images:"; sort -u "$digests"; fi; } > "$msg"
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
  tag -a "v$v" -F "$msg" "${GITHUB_SHA:?}"
rm -f "$msg"
git push origin "refs/tags/v$v"
echo "Tag v$v gesetzt" >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
