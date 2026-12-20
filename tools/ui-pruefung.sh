#!/bin/sh
# Oberflächen-Prüfung der Statusseite (E45: UI-Prüfung mit gemeinsam/ui). Vor jedem Commit, der index.html,
# impressum.html, datenschutz.html, status.css oder status.js ändert. Braucht nur Docker.
# Startet im Container einen Webserver auf localhost:8000 (die Seite liest dann history/ neben sich und die
# Meldungen aus probe/issues.json; beides gibt tools/ui-pruefung.py selbst vor) und prüft jede Seite in Chromium
# (Handy, Laptop, großer Bildschirm) und als iPhone in WebKit, mit breiter Schrift (gemeinsam/ui/schriften.sh). Fotos: tools/shots/. Erwartet: „0 Befunde“.
set -eu
cd "$(dirname "$0")/.."
PW=mcr.microsoft.com/playwright/python:v1.66.1-noble
# Für den Lauf in Teilen (gemeinsam/ui/parallel.py) gehen ROLLEN, GROESSEN und TEIL in den Container; Fotos nur
# beim vollen Lauf vorher löschen, sonst löscht ein Teil die Fotos des anderen.
[ -z "${ROLLEN:-}${GROESSEN:-}${TEIL:-}" ] && rm -rf tools/shots
mkdir -p tools/shots
docker run --rm --ulimit core=0 --shm-size=1g -e ROLLEN -e GROESSEN -e TEIL -v "$PWD:/w:ro" -v "$PWD/tools/shots:/shots" "$PW" sh -c '
  sh /w/gemeinsam/ui/schriften.sh || exit 1
  pip install -q --root-user-action=ignore playwright==1.66.1 2>/dev/null
  cd /w && python3 -m http.server 8000 --bind 127.0.0.1 >/dev/null 2>&1 &
  for i in 1 2 3 4 5 6 7 8 9 10; do python3 -c "import urllib.request as u; u.urlopen(\"http://localhost:8000/\")" 2>/dev/null && break; sleep 0.5; done
  python3 /w/tools/ui-pruefung.py'
