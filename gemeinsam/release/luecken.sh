#!/bin/sh
# Lückenprüfung eines frisch gebauten Images vor dem Hochladen (E39), im Release-Ablauf:
#   gemeinsam/release/luecken.sh <image:tag>
# Scheitert bei kritischen Lücken, für die es eine Korrektur gibt (Basis-Image oder Paket aktualisieren).
# Vorher: kein Zwischenspeicher der Paketverwaltung im Image (zwischenspeicher.sh, Fassung 6) und keine GPL/AGPL-
# Python-Pakete (lizenzen.py, Fassung 7; Ausnahmen mit Grund in .lizenzen-ausnahmen).
# Ausnahmen mit Begründung: .grype.yaml im Wurzelordner der App (ignore: - vulnerability: CVE-…).
set -eu
img="${1:?Aufruf: luecken.sh <image:tag>}"
. "$(dirname "$0")/werkzeuge.env"
"$(dirname "$0")/zwischenspeicher.sh" "$img"
# Lizenzen der Python-Pakete (Fassung 7), nur in Images mit Python
if docker run --rm --entrypoint python "$img" -c "" >/dev/null 2>&1; then
  ausnahmen=""; [ -f .lizenzen-ausnahmen ] && ausnahmen=$(sed -e 's/#.*//' .lizenzen-ausnahmen | tr -s ' \t' '\n' | grep -E '^[A-Za-z0-9_.-]+$' || true)
  # shellcheck disable=SC2086  # Ausnahmen als einzelne Argumente
  docker run --rm -i --entrypoint python "$img" -I - $ausnahmen < "$(dirname "$0")/lizenzen.py"
fi
cfg=""; [ -f .grype.yaml ] && cfg="-v $PWD/.grype.yaml:/.grype.yaml:ro"
# shellcheck disable=SC2086
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock $cfg "$GRYPE_IMAGE" \
  "docker:$img" --only-fixed --fail-on critical -o table
