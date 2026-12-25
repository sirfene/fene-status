# Stand für die App-Administration
Aktualisiert: 2026-12-25
Fassung: 57
Grundregeln: 3.17

## Wartet auf Freigabe des Betreibers
- nichts

## Zuletzt erledigt
- Fassung 57 übernommen (Grundregeln 3.17), Prüfungen grün (lokal und im Container). Schutz vor JSON-Bomben
  entfällt: statische Seite ohne API, nimmt keine Körper an (`test_schutz` überspringt die Kopie, kein `schutz`).
  Gepusht (1df1f39, 25.12.2026): CI und Pages „success“, Seite unverändert 0.3.8.
- Version 0.3.8: vergangene Meldungen ab der sechsten eingeklappt („Ältere Meldungen (n)“, `details`, kein Knopf –
  `durchklicken()` entfällt weiter); UI-Prüfung prüft es (Gegenprobe 2 Befunde), 0 Befunde, Prüfungen grün.
  Gepusht (6cadb6d, 21.12.2026): CI und Pages „success“, live 0.3.8.
- Fassung 56 übernommen (nur holen) und gepusht (6c8f454): CI und Pages „success“, UI-Prüfung 0 Befunde.
- Fassung 53–55 übernommen (Grundregeln 3.16), Prüfungen grün (lokal und im Container). 53: Playwright-Container
  hängt das Repo samt `tools/` nur lesend ein, schreibbar nur `tools/shots`; kein Werkzeug, keine Images. 54:
  `AGENTS.md` ohne Doppeltes (eigene Regeln: Anrede, lokal ansehen, UI-Prüfung). 55: `wahlprobe()` hat nichts zu
  prüfen – keine Wahlknöpfe, Auswahlfelder oder `fieldset` in `index.html`/`status.js`. UI-Prüfung 0 Befunde.
- Fassung 52 übernommen (Grundregeln 3.13), Prüfungen grün (lokal und im Container). Listen gegen die Ausnahmen
  geprüft: Dienste, Wartungen, Meldungen bleiben kurz und nach Zeit geordnet – keine Suche, kein Sortieren.
  UI-Prüfung mit den geänderten `hilfen()` und `erklaerabsatz` 0 Befunde.
- Fassung 51 übernommen (Grundregeln 3.12), Prüfungen grün (lokal und im Container). Vorschlag vom 21.12. als
  übernommen eingetragen; Gegenprobe: keine Knöpfe in `index.html`, `status.js` erzeugt keine, UI-Prüfung 0 Befunde.
- Fassung 50 und 0.3.7 gepusht (d807e03, 21.12.2026): CI und Pages „success“, live 0.3.7 (`status.css` mit
  Variablen ausgeliefert).
- Fassung 48–50 übernommen (Grundregeln 3.11), Prüfungen grün (lokal und im Container). 49: eigene CSP-Regel aus
  `AGENTS.md` gestrichen (steht jetzt in den Grundregeln); `ui-pruefung.py` ruft `fene_ui.hilfen()` auf Laptop und
  iPhone (kein „?“ nötig, kein grauer Erklärsatz: `erklaerabsatz` ohne Befund); `durchklicken()` nicht eingebaut –
  die Seite hat keine Knöpfe (Vorschlag vom 21.12.). Grundregeln gegen den Stand: Farben jetzt über Variablen
  (0.3.7, 12 neue Variablen, Regeln nach Einsetzen der Werte zeichengleich mit vorher), CSP unverändert, Laden mit
  Zustand „lädt“, Beispieldaten erfunden; „Listen“ siehe Vorschlag. 50: Protokoll, Rückfragen, Köder betreffen die
  Statusseite nicht (keine Anmeldung, keine Daten). UI-Prüfung 0 Befunde (47 s).
- Fassung 46 übernommen (Playwright 1.66.1), Prüfungen grün (lokal und im Container). `werkzeuge.py --setzen`
  hob `tools/ui-pruefung.sh` (der Lauf von `holen.sh` selbst lief noch mit dem alten Skript); `docs/lizenzen.md`
  nennt statt der Version „Version aus `gemeinsam/werkzeuge.json`“. UI-Prüfung 0 Befunde (38 s, 20 Fotos); großer
  Prüflauf in zwei Teilen (`parallel.py`, Handy/iPhone und Laptop/groß) 0 Befunde – keine Abweichung.
- Fassung 45 übernommen (Grundregeln 3.9), Prüfungen grün (lokal und im Container). `--art kunde` entfällt
  (statische App ohne Werkzeug und Instanzen, nichts auszuliefern). `fene-app.json`: `"ui_gemeinsam": ["status.css"]`;
  `ui_zaehler.py --zeigen` ohne Ausgabe, weil es ohne Release-Tags kein `tools/ui-review-stand` gibt (E45) – jede
  UI-Prüfung prüft weiter alle Seiten in allen Lagen.
- Fassung 44 übernommen (`parallel.py` schließt die Ablage), Prüfungen grün (lokal und im Container);
  `python3 -X dev -m unittest discover -s gemeinsam/pruefen` ohne ResourceWarning. Sonst nichts zu tun.
- Fassung 43 übernommen (uv 0.14.0), Prüfungen grün (lokal und im Container): die Statusseite nutzt kein uv
  (kein Image, keine `uv.lock`), nichts zu heben; Playwright unverändert, kein Prüflauf nötig.

## Letzte Durchsicht
2026-12-13: 1 Befund behoben (reine Doku-Commits starteten die CI; jetzt `docs/**` in `paths-ignore`), 2 kleine
Befunde für das nächste Release der Seite vorgemerkt (mit 0.3.4 erledigt), nichts wartet auf Freigabe.
- Aufräumen: keine verwaisten Dateien, `.gitignore` deckt `probe/`, `tools/shots/` ab, nur Branch `main`. Docker: die
  Statusseite hat keine eigenen Images, Container oder Volumes (die Playwright-Images teilen sich die Apps). Kein
  Server.
- Programmstruktur: keine Überlängen (`status.js` 273 Zeilen). Vorgemerkt in `status.js` (ändert Ausgeliefertes,
  deshalb mit der nächsten Änderung der Seite): `issueDienst` bildet die Label-Namen selbst statt `issueNamen` zu
  nutzen; Pfad `laedt` in `PFADE` wird nie benutzt.
- Last: die Seite lädt alle 5 Minuten zwei Messdateien, die Zusammenfassung und eine Seite Issues (12 API-Abrufe je
  Stunde und Besucher, Grenze ohne Anmeldung 60) – passt zum Takt von Upptime.
- Sicherheit: `ruff check --select S,B` für `tools/` ohne Befund; keine npm-Pakete, keine Endpunkte, keine Cookies,
  kein Container im Betrieb; CSP unverändert streng (die UI-Prüfung meldet Verstöße).
- Kosten: öffentliches Repo, Actions ohne Minutenverbrauch; die Abrechnung lässt sich mit dem `gh`-Zugang nicht
  lesen (Scope `user` fehlt). Keine externen Dienste außer GitHub.
