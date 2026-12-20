#!/bin/sh
# Gemeinsame Teile aus fene-app-admin in diese App übernehmen (E36, E46), im Repo der App aufrufen:
#   gemeinsam/holen.sh [pfad-zu-fene-app-admin]            (Vorgabe ~/fene-apps/app-admin, sonst ~/fene-app-admin)
#   gemeinsam/holen.sh --pruefen [pfad-zu-fene-app-admin]  nur nachsehen, ob es eine neuere Fassung gibt (Grundregel 12:
#                                                          zu Beginn jeder Sitzung); ändert nichts
# Neue App ohne gemeinsam/: ~/fene-apps/app-admin/gemeinsam/holen.sh (Ziel ist immer das Git-Repo des aktuellen Ordners)
# Ersetzt den Ordner gemeinsam/ vollständig durch den veröffentlichten Stand der Quelle (Commit auf origin/main,
# nie ungespeicherte Änderungen), übernimmt die „Gemeinsamen Regeln“ wörtlich in AGENTS.md (regeln.py, ab Fassung 13),
# hebt Playwright und uv auf die Vorgabe aus werkzeuge.json (werkzeuge.py --setzen, ab Fassung 46), zeigt die Aufgaben
# der neuen Fassungen (AUFGABEN.md) und führt die gemeinsamen Prüfungen aus. Ändert sonst nichts;
# committen macht die App selbst („Gemeinsam: Fassung …“). In gemeinsam/ nie von Hand ändern – Vorschläge:
# gemeinsam/LIESMICH.md.
set -eu
nur=""; if [ "${1:-}" = --pruefen ]; then nur=1; shift; fi
src=${1:-$HOME/fene-apps/app-admin}
# alter Ort (bis Fassung 19) als Rückfall
[ -n "${1:-}" ] || [ -d "$src" ] || src=$HOME/fene-app-admin
app=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "Nicht in einem Git-Repo aufgerufen." >&2; exit 2; }
app=$(cd "$app" && pwd -P)
[ -f "$src/gemeinsam/FASSUNG" ] || { echo "Quelle nicht gefunden: $src/gemeinsam" >&2; exit 2; }
[ "$(cd "$src" && pwd -P)" != "$app" ] || { echo "Das ist die Quelle selbst – nichts zu holen." >&2; exit 2; }
# den veröffentlichten Stand holen (nur lesen); ohne Netz gilt der zuletzt geholte
git -C "$src" fetch -q origin main 2>/dev/null \
  || echo "Hinweis: Quelle nicht abrufbar – verglichen wird mit dem zuletzt geholten Stand." >&2
# nur Veröffentlichtes: der letzte Commit, der gemeinsam/ ändert, muss auf origin/main liegen
rev=$(git -C "$src" log -1 --format=%H origin/main -- gemeinsam)
[ -n "$rev" ] || { echo "origin/main der Quelle kennt gemeinsam/ noch nicht (git -C $src fetch?)" >&2; exit 1; }
alt=$(cat "$app/gemeinsam/FASSUNG" 2>/dev/null || echo "keine")
quelle=$(git -C "$src" show "$rev:gemeinsam/FASSUNG")
nr() { case "$1" in [0-9]*) echo "${1%% *}" ;; *) echo 0 ;; esac; }
# Aufgaben der Fassungen nach $1 aus AUFGABEN.md (Datei auf stdin)
aufgaben() {
  awk -v ab="$1" '/^## Fassung [0-9]+/ { zeigen = ($3 + 0 > ab + 0) } zeigen'
}
if [ -n "$nur" ]; then
  if [ "$(nr "$alt")" -ge "$(nr "$quelle")" ]; then
    echo "gemeinsam/: aktuell (Fassung $alt)"
  else
    echo "gemeinsam/: neu ist Fassung $quelle (hier $alt) – gemeinsam/holen.sh, danach diese Aufgaben:"
    git -C "$src" show "$rev:gemeinsam/AUFGABEN.md" 2>/dev/null | aufgaben "$(nr "$alt")" || true
  fi
  exit 0
fi
if ! git -C "$src" diff --quiet "$rev" HEAD -- gemeinsam || [ -n "$(git -C "$src" status --porcelain -- gemeinsam)" ]; then
  echo "Hinweis: Die Quelle hat in gemeinsam/ Änderungen, die noch nicht veröffentlicht sind – übernommen wird origin/main." >&2
fi
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git -C "$src" archive "$rev" gemeinsam | tar -x -C "$tmp"
rm -rf "$app/gemeinsam"
cp -R "$tmp/gemeinsam" "$app/gemeinsam"
neu=$(cat "$app/gemeinsam/FASSUNG")
echo "gemeinsam/: Fassung $alt → $neu (Quelle ${rev%"${rev#????????????}"})"
cd "$app"
# Gemeinsame Regeln wörtlich in AGENTS.md (veröffentlichter Stand der Grundregeln)
if [ -f AGENTS.md ] && git -C "$src" show "origin/main:docs/app-grundregeln.md" > "$tmp/regeln.md" 2>/dev/null; then
  python3 gemeinsam/regeln.py "$tmp/regeln.md" AGENTS.md \
    || echo "AGENTS.md: Gemeinsame Regeln bitte von Hand übernehmen (Vermerk oder Block nicht gefunden)" >&2
fi
# Werkzeug-Versionen der App auf die Vorgabe (Skripte, Dockerfiles, CI, AGENTS.md)
python3 gemeinsam/werkzeuge.py --setzen || echo "Werkzeug-Versionen bitte von Hand heben (gemeinsam/werkzeuge.py)" >&2
if [ "$(nr "$alt")" -lt "$(nr "$neu")" ] && [ -f gemeinsam/AUFGABEN.md ]; then
  echo "Aufgaben der neuen Fassungen (gemeinsam/AUFGABEN.md):"
  aufgaben "$(nr "$alt")" < gemeinsam/AUFGABEN.md
fi
if [ "$(uname)" != Linux ]; then
  echo "Hinweis: Unter $(uname) sind die Werkzeug-Prüfungen übersprungen. Wie in der CI:" >&2
  echo "  sh gemeinsam/pruefen/container.sh   (mit git, sonst überspringt test_migrationen)" >&2
fi
python3 -m unittest discover -s gemeinsam/pruefen
