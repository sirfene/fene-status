# Stand für die App-Administration
Aktualisiert: 2026-12-17
Fassung: 38
Grundregeln: 3.7

## Wartet auf Freigabe des Betreibers
- nichts

## Zuletzt erledigt
- Fassung 38 gepusht (61a68ff, 17.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 38 übernommen (Grundregeln 3.7), Prüfungen grün (lokal und im Container). UI-Prüfung umgestellt:
  `fene_ui.durchgaenge(["gast"], …)` mit den gemeinsamen Größen und `iphone` (WebKit), Teile über `fene_ui.teil()`
  = Lagen `ruhig`, `lage`, `ausfall`, Seitenaufrufe über `fene_ui.laden()` (hängende Seite = Befund „laden“).
  `tools/ui-pruefung.sh` gibt `ROLLEN`, `GROESSEN`, `TEIL` an den Container und löscht die Fotos nur beim vollen
  Lauf. Ergebnis 0 Befunde (voll 36 s). Gegenprobe mit eingebautem Fehler (`.dienst { min-width: 700px }`, danach
  entfernt): nacheinander 4 Befunde, mit `parallel.py --kerne 2 "TEIL=ruhig" "TEIL=lage,ausfall"` dieselben
  4 Befunde. `GROESSEN=tablet` bricht ab. Abstände als App betreffen die Statusseite nicht (keine App-Leisten).
- Fassung 37 gepusht (88d62bd, 15.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 35–37 übernommen (Grundregeln 3.6), Prüfungen grün (lokal und im Container). 35 und 36: nichts (keine
  Anmeldung, keine Personendaten). 37: `tools/ui-pruefung.sh` ruft vor dem Lauf `gemeinsam/ui/schriften.sh` (DejaVu
  Sans, Abbruch, wenn sie fehlt), `tools/ui-pruefung.py` nimmt `fene_ui.GROESSEN` (großer Bildschirm 2560 × 1440,
  Foto in dieser Größe geprüft); neue Regeln `text-neben` und `reiter-aktiv` laufen mit. Ergebnis: 0 Befunde, nichts
  unter `ohne`. Demo, Passkeys, Statusleiste, „als App“ und Leiste betreffen die Statusseite nicht.
- Fassung 34 übernommen (Grundregeln unverändert 3.3), Prüfungen grün (lokal und im Container). Für die
  Statusseite nichts (keine Docker-Netze, kein Update über den Ausführer, daher auch keine Signatur auf s1).
- Fassung 33 gepusht (839cd9b, 14.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 33 übernommen (Grundregeln 3.3), Prüfungen grün (lokal und im Container; `test_kennzahlen` überspringt
  statische Apps). Laut Aufgabe nur die Regeln: keine Anmeldung (keine Ladezeit), keine Kennzahlen,
  keine Images und Tags (keine Digests in der Signatur), kein Werkzeug (keine Kapazitätsprobe).
- Fassung 32 gepusht (6665c6a, 14.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 32 übernommen (Grundregeln 3.2), Prüfungen grün: Vorschlag „UI-Zähler ohne Release-Tags“ übernommen –
  ohne Tags entfällt der Zähler, solange jede UI-Prüfung alle Seiten prüft (bei `tools/ui-pruefung.sh` so).
  `ui_pfade` wieder entfernt, kein `tools/ui-review-stand`; der Hook bleibt (Pflichtteil, schweigt ohne Stand).
- Fassung 31 gepusht (58db927, 14.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 31 übernommen (Grundregeln 3.1), Prüfungen grün: zweiter SessionStart-Hook (`ui_zaehler.py`) in
  `.claude/settings.json`, `ui_pfade` in `fene-app.json` (drei Seiten, CSS, JS, `fonts/`). Kein alter Zähler unter
  `.git/` vorhanden. `tools/ui-review-stand` nicht angelegt: die Statusseite hat keine Release-Tags, der Zähler
  schwiege mit jedem Wert; unschädlich, weil jede UI-Prüfung alle Seiten prüft (Vorschlag vom 14.12.). Vorschlag
  „`VERSION` gegen den Changelog“ erledigt (war schon durch `test_versionen` erfüllt), eigene Regel gestrichen.
- Fassung 30 gepusht (6843672, 14.12.2026): CI und Pages „success“, Seite unverändert 0.3.6.
- Fassung 29 und 30 übernommen (Grundregeln 3.0), Prüfungen grün (lokal und im Container). 29: für die Statusseite
  nichts (keine Anmeldung, keine API, keine Datenbank – kein Köder, keine Leistungsmessung, keine Netze). 30:
  Regel-Diät der eigenen Regeln in `AGENTS.md`: gestrichen, was die Gemeinsamen Regeln oder „Statische Apps“ schon
  sagen (Behaupte nie …, keine Instanzadressen/Secrets, kein Hinweis auf GitHub, Commits/Push) oder eine Prüfung
  durchsetzt (Aktionen per SHA: `test_ci`, Changelog-Format: `test_changelog`). Behalten: `VERSION` passend zum
  Changelog – das prüft kein Test (Vorschlag an die App-Administration); „Aufbau“ ohne Herkunft und
  Datum. Kein Release (nichts Ausgeliefertes), daher auch keine Signatur nach E52 – die Statusseite hat keinen
  Release-Ablauf und keine Images.
- 0.3.6 gepusht und live (14.12.2026): CI und Pages-Bereitstellung auf Anhieb „success“.
- Fassung 28 übernommen (Grundregeln 2.17), Prüfungen grün (lokal und im Container), UI-Prüfung 0 Befunde. Laut
  Aufgabe für die Statusseite nur die Kopie; `leerlauf.py` entfällt (kein Container, keine Datenbank, kein Werkzeug).
  Die Regel „Leerlauf“ trifft aber die Oberfläche: `status.js` lud alle 5 Minuten neu, auch im verdeckten Tab. Jetzt
  nur bei sichtbarer Seite, beim Sichtbarwerden sofort, falls älter als 5 Minuten (0.3.6). Mit Playwright und
  nachgestellter Uhr geprüft: sichtbar nach 5 Minuten neu geladen, verdeckt 15 Minuten lang nichts, beim
  Sichtbarwerden einmal.
- 0.3.5 gepusht und live (13.12.2026): CI grün; Pages-Bereitstellung scheiterte bei GitHub („Deployment failed, try
  again later“), nach Wiederholung grün. Zweites Mal an diesem Tag (0.3.4: Zeitüberschreitung) – fällt es weiter
  auf, als Vorschlag melden (z. B. Wiederholung im Ablauf).
- Vorschlag (b) geprüft (13.12.2026): App-Administration 1.35.8 (Tag v1.35.8, Release-Ablauf grün) stößt `uptime.yml`
  per `workflow_dispatch` an – Läufe ab 20:07 UTC im Abstand von 5 Minuten, je etwa 12 s, alle „success“; Umsetzung
  entspricht der Anweisung (Takt auch nach Fehlern, 204/403/404, Anzeige, „Zu tun“ nach 30 Minuten, Tests).
  Vorschlag auf „übernommen“, Seite wieder „alle 5 Minuten“ (0.3.5).
- 0.3.4 gepusht und live (13.12.2026): CI grün, Pages-Bereitstellung nach einer Zeitüberschreitung bei GitHub
  einmal wiederholt, dann grün; Seite zeigt „Von außen regelmäßig geprüft“.
- Prüfhäufigkeit (Entscheidung Betreiber 13.12.): (a) Seite nennt keinen Takt und keine Zeit der letzten Prüfung mehr
  (0.3.4, UI-Prüfung 0 Befunde); (b) eingeplant als Vorschlag mit genauer Anweisung in
  `docs/vorschlaege-app-administration.md` (Anstoß per `workflow_dispatch` aus der App-Administration, Token
  zusätzlich „Actions: Lesen und Schreiben“). Eigene Alarme bleiben bei UptimeRobot.
- Fassung 26 und 27 gepusht (14db0d6, kein Release); Erreichbarkeitsprüfung mit `actions/checkout` v7.0.1 von Hand
  gestartet: „success“, Upptime läuft auf Node 24 ohne Fehler
- Fassung 27 übernommen, Prüfungen grün (lokal und im Container); Angriffsproben betreffen die Statusseite nicht
- Fassung 24–26 übernommen, Prüfungen grün (lokal und im Container): `actions/checkout` v7.0.1 in allen vier
  Abläufen (auch Upptime) und in `docs/lizenzen.md`; ruff `S`/`B` fest: kein Python-Projekt mit `pyproject.toml`
  (nur `tools/ui-pruefung.py`, am 13.12. ohne Befund); Angriffsproben (25, 26): keine API, nichts zu tun
- Fassung 23 und Durchsicht gepusht (85a8dc8): CI und Pages „success“
- Fassung 21–23 übernommen: 21 nichts zu tun; 22/23 `test_laengen` (Python 3.15 im Container, mit git) und
  `test_npm_audit` (keine `package-lock.json`) ohne Eintrag grün, keine Überlängen; erste Durchsicht (unten)
- 0.3.3 gepusht (c51acb1): CI und Pages-Auslieferung „success“
- UI-Prüfung mit `gemeinsam/ui` eingerichtet (`tools/ui-pruefung.sh`, Grundregeln „Statische Apps“): 0 Befunde;
  dabei behoben: Zustand „Wartung“ im Kasten, Überschrift Datenschutz auf dem Handy zu breit (0.3.3)
- 0.3.2 gepusht (ceb21da): CI und Pages-Auslieferung „success“
- Fassung 10–20 übernommen (von Fassung 9), Prüfungen grün (lokal und `gemeinsam/pruefen/container.sh`):
  - 10, 11, 16: nichts zu tun
  - 12: kein Browser-Container und kein `chmod` im Repo – nichts zu tun
  - 13: `AGENTS.md` mit den Gemeinsamen Regeln zwischen den Marken (Vermerk Fassung 2.15), diese Datei angelegt
  - 14: SessionStart-Hook aus `gemeinsam/claude-settings.json` in `.claude/settings.json`
  - 15: keine Datenbank; die Seite liest nur statische Dateien – nichts zu tun
  - 17–19: kein Caddy, keine Anmeldung, kein Hochladen, kein Web-Image – betrifft die statische Seite nicht
  - 20: Pfade auf `~/fene-apps/app-admin`, keine `*.code-workspace` im Repo
- Version 0.3.2 mit Changelog (Bereich Entwicklung)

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
