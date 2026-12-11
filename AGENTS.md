# AGENTS.md – Regeln für Coding-Agenten

## Projekt in einem Satz
Statusseite von Feneberg IT (status.feneberg-it.de): zeigt je App, ob sie erreichbar ist, geplante Wartungen und
vergangene Meldungen. Statische App nach E45 (GitHub Pages, kein Server, kein Release-Ablauf).

## Gemeinsame Regeln
Es gelten die Grundregeln aller Fene-Apps (`docs/app-grundregeln.md` in der Verwaltung, Abschnitt „Statische Apps“).
`gemeinsam/` ist eine Kopie aus der Verwaltung: nie hier ändern, nur mit `gemeinsam/holen.sh` erneuern.
Prüfung: `python3 -m unittest discover -s gemeinsam/pruefen` oder `sh gemeinsam/pruefen/container.sh`.

## Aufbau
- `.upptimerc.yml`, `.github/workflows/uptime.yml`, `response-time.yml`, `summary.yml`: Upptime prüft alle 5 Minuten
  und schreibt nach `history/` (Commits mit `[skip ci]`). Upptime-Seite und README von Upptime werden nicht genutzt.
- `index.html`, `status.css`, `status.js`: eigene Seite im Erscheinungsbild Feneberg IT (E45). Liest
  `history/<slug>.yml`, `history/summary.json` und die Issues (Wartung: Label `maintenance`, regelmäßige Fenster mit
  `wiederkehrend:` im Kommentarblock, je Fenster ein Issue, das die App-Administration wieder öffnet; Störungen: Label `status`).
- Die geprüften Adressen sind Secrets (`PULTNACHBAR_URL`, `GSCHAFFT_URL`): je App genau eine Instanz, die Zahl der
  Instanzen erscheint nirgends.

## Harte Regeln
1. Keine Adressen von Instanzen, Kundennamen oder Secrets in Code, Daten oder Doku.
2. Auf der Seite kein Hinweis auf GitHub-Konto oder Repo (Daten werden nur im Hintergrund geladen).
3. Keine fremden Dienste einbinden (keine CDN-Schriften, kein Tracking); CSP in `index.html` nicht aufweichen.
4. Aktionen nur per SHA angeheftet (`gemeinsam/aktionen.json`).
5. Code englisch oder deutsch wie vorhanden, Oberfläche deutsch, Ansprache neutral.
6. Behaupte nie, dass etwas funktioniert, ohne es ausgeführt zu haben.

## Konventionen
- Jede ausgelieferte Änderung: Eintrag in `CHANGELOG.md` und passende `VERSION`.
- Commits thematisch, deutsch. Push fragt beim Betreiber nach.
- Lokal ansehen: `python3 -m http.server` im Ordner und `http://localhost:8000` – dann liest die Seite `history/`
  neben sich statt aus dem Repo und Meldungen aus `probe/issues.json` (Beispieldaten, `probe/` ist ignoriert).
