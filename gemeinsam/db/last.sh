#!/bin/sh
# Datenbank-Last prüfen (Grundregel „Datenbank-Last“, Fassung 15): führt gemeinsam/db/last.sql aus – nur lesend
# (READ ONLY, nur Statistik und Katalog, keine Inhalte) – und endet mit 1, wenn ein BEFUND-Abschnitt Zeilen hat.
#   gemeinsam/db/last.sh                         lokal: docker compose exec -T db, Anmeldung aus POSTGRES_USER/_DB
#   gemeinsam/db/last.sh <befehl …>              eigener Befehl, der SQL von stdin an psql gibt, z. B. auf dem Server
#     gemeinsam/db/last.sh docker compose -f docker-compose.prod.yml exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
# Mehrere Datenbanken in einem Container (eine je Instanz): je Datenbank aufrufen, mit -d <name> statt "$POSTGRES_DB".
# Die Zahlen gelten seit dem letzten Zurücksetzen der Statistik (erste Zeile); aussagekräftig ist die echte Datenbank.
set -eu
sql="$(dirname "$0")/last.sql"
if [ $# -eq 0 ]; then
  set -- docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
fi
out=$("$@" < "$sql" 2>&1) || { printf '%s\n' "$out" >&2; echo "last.sh: psql gescheitert" >&2; exit 2; }
printf '%s\n' "$out"
n=$(printf '%s\n' "$out" | awk '
  /^== / { befund = ($2 == "BEFUND"); kopf = 0; next }
  befund && /^-+(\+-+)*$/ { kopf = 1; next }
  befund && kopf && NF { n++ }
  END { print n + 0 }')
if [ "$n" -gt 0 ]; then echo "Datenbank-Last: $n Befund(e)"; exit 1; fi
echo "Datenbank-Last: 0 Befunde"
