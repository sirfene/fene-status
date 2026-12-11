#!/bin/sh
# Gemeinsame Teile aus fene-app-admin in diese App übernehmen (E36), im Repo der App aufrufen:
#   gemeinsam/holen.sh [pfad-zu-fene-app-admin]      (Vorgabe ~/fene-app-admin)
# Neue App ohne gemeinsam/: ~/fene-app-admin/gemeinsam/holen.sh (Ziel ist immer das Git-Repo des aktuellen Ordners)
# Ersetzt den Ordner gemeinsam/ vollständig durch den veröffentlichten Stand der Quelle (Commit auf origin/main,
# nie ungespeicherte Änderungen) und führt danach die gemeinsamen Prüfungen aus. Ändert sonst nichts; committen
# macht die App selbst („Gemeinsam: Fassung …“). In gemeinsam/ nie von Hand ändern – Vorschläge: gemeinsam/LIESMICH.md.
set -eu
src=${1:-$HOME/fene-app-admin}
app=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "Nicht in einem Git-Repo aufgerufen." >&2; exit 2; }
app=$(cd "$app" && pwd -P)
[ -f "$src/gemeinsam/FASSUNG" ] || { echo "Quelle nicht gefunden: $src/gemeinsam" >&2; exit 2; }
[ "$(cd "$src" && pwd -P)" != "$app" ] || { echo "Das ist die Quelle selbst – nichts zu holen." >&2; exit 2; }
# nur Veröffentlichtes: der letzte Commit, der gemeinsam/ ändert, muss auf origin/main liegen
rev=$(git -C "$src" log -1 --format=%H origin/main -- gemeinsam)
[ -n "$rev" ] || { echo "origin/main der Quelle kennt gemeinsam/ noch nicht (git -C $src fetch?)" >&2; exit 1; }
if ! git -C "$src" diff --quiet "$rev" HEAD -- gemeinsam || [ -n "$(git -C "$src" status --porcelain -- gemeinsam)" ]; then
  echo "Hinweis: Die Quelle hat in gemeinsam/ Änderungen, die noch nicht veröffentlicht sind – übernommen wird origin/main." >&2
fi
alt=$(cat "$app/gemeinsam/FASSUNG" 2>/dev/null || echo "keine")
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git -C "$src" archive "$rev" gemeinsam | tar -x -C "$tmp"
rm -rf "$app/gemeinsam"
cp -R "$tmp/gemeinsam" "$app/gemeinsam"
neu=$(cat "$app/gemeinsam/FASSUNG")
echo "gemeinsam/: Fassung $alt → $neu (Quelle ${rev%"${rev#????????????}"})"
cd "$app"
if [ "$(uname)" != Linux ]; then
  echo "Hinweis: Unter $(uname) sind die Werkzeug-Prüfungen übersprungen. Wie in der CI:" >&2
  echo "  sh gemeinsam/pruefen/container.sh   (mit git, sonst überspringt test_migrationen)" >&2
fi
python3 -m unittest discover -s gemeinsam/pruefen
