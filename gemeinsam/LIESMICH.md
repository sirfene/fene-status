# Gemeinsame Teile aller Fene-Apps (E36)

Quelle: fene-app-admin `gemeinsam/`. Jede App hat davon eine **wörtliche Kopie** im eigenen Repo unter `gemeinsam/`
und ändert darin nie etwas. Fassung: `gemeinsam/FASSUNG`. Warum so: `docs/konzept.md` der App-Administration, E36.

| Datei | Wozu |
|---|---|
| `pruefen/` | Prüfungen, die jede App in ihrer CI ausführt: `python3 -m unittest discover -s gemeinsam/pruefen` (nur Standardbibliothek, ab Python 3.9) |
| | Unter macOS überspringt das die Werkzeug-Prüfungen (nur Linux). Lokal wie in der CI: `sh gemeinsam/pruefen/container.sh` (mit git, sonst überspringt `test_migrationen`) |
| `pruefen/test_changelog.py` | Changelog: Versionen, Bereiche, **Neu**/**Geändert**/**Behoben** |
| `pruefen/test_versionen.py` | eine Version an allen Stellen und im Changelog |
| `pruefen/test_ci.py` | CI-Abläufe: ein Job, Abbruch älterer Läufe, Doku startet nichts, „Version …“ nicht doppelt; Release beim Version-Commit auf main mit Prüfung, Lückenprüfung, Signatur und Tag aus `release/`; Aktionen nur aus `aktionen.json`; statische App (`ci.release` null, E45) ohne Release-Regeln |
| `pruefen/test_migrationen.py` | veröffentlichte Migrationen unverändert: Arbeitsstand gegen den neuesten lokalen Tag (ohne git übersprungen; der Release-Ablauf prüft gegen origin in `release.py`) |
| `pruefen/test_lizenzen.py` | keine GPL/AGPL in `package-lock.json`, jede direkte Abhängigkeit in `docs/lizenzen.md` |
| `pruefen/test_zwischenspeicher.py` | Gegenprobe zu `release/zwischenspeicher.sh`: Zwischenspeicher von uv, pip oder npm im Image gibt einen Befund |
| `holen.sh`, `regeln.py`, `AUFGABEN.md` | Übernahme (Grundregel 12): neue Fassung holen (nur Veröffentlichtes von `origin/main`), „Gemeinsame Regeln“ in `AGENTS.md`, Aufgaben je Fassung, danach prüfen |
| `pruefen/test_regeln.py` | Gegenprobe zu `regeln.py` |
| `pruefen/test_browser.py` | jedes `docker run` eines Playwright-Images mit `--ulimit core=0` (keine Speicherabzüge im Repo-Ordner, Fassung 12) und `--shm-size=1g` (Chromium 1.66 stürzt mit den 64 MB `/dev/shm` von Docker ab, Fassung 42) |
| `pruefen/test_werkzeug.py`, `auftraege.json` | Werkzeug nach der Ausführer-Schnittstelle: lehnt Falsches ab (Exit 2, nichts aufgerufen) und nimmt jeden Aufruf aus `auftraege.json` – so, wie der Ausführer ihn aus den Angaben der Verwaltung baut – mit `FENE_NUR_PRUEFEN=1` an (Exit 0, nichts aufgerufen; Fassung 47) |
| `pruefen/test_werkzeuge.py`, `werkzeuge.json`, `werkzeuge.py` | Playwright und uv (Image und pip) genau in der Version aus `werkzeuge.json` (Fassung 41, `stack.md` 13); `holen.sh` hebt die Stellen in Skripten, Dockerfiles, CI und `AGENTS.md` selbst (`werkzeuge.py --setzen`, Fassung 46), keine App ändert sie von Hand. Mit 1.66: Chromium lenkt den Hostnamen `web` auf HTTPS um (Containernamen nehmen); für Passkeys o. Ä. ohne TLS `chromium.launch(channel="chromium", args=["--unsafely-treat-insecure-origin-as-secure=<adresse>"])`, die „headless shell“ beachtet den Schalter nicht (Fassung 42) |
| `pruefen/test_caddy.py` | Caddy-Dateien, die weiterreichen, begrenzen die Größe von Anfragen (Fassung 17) |
| `pruefen/test_laengen.py` | höchstens 800 Zeilen je Programmdatei, 80 je Python-Funktion; Bestehendes in `laengen` der `fene-app.json` (darf nicht wachsen, Fassung 22) |
| `pruefen/test_npm_audit.py` | keine Lücken HIGH/CRITICAL in ausgelieferten npm-Paketen (`npm audit --omit=dev`; ohne npm oder Netz übersprungen, Fassung 22) |
| `pruefen/test_vhtml.py` | jedes `v-html` mit Begründung `vue/no-v-html -- <Grund>` höchstens fünf Zeilen davor (Fassung 25) |
| `proben/proben.py`, `proben/bomben.py` | Angriffsproben gegen die lokal laufende App (Angaben `proben` in `fene-app.json`, nur Loopback und private Netze; in der Durchsicht und vor größeren Releases, Fassungen 25 und 26): Zugang, Bremse, Last, Größe, JSON-Bombe (Fassung 57), Köpfe; mit Sitzung Bild-, XLSX- und PDF-Bomben, Formel im Export, Ablage füllen |
| `DURCHSICHT.md` | feste Liste für die monatliche Durchsicht (Grundregel „Durchsicht“, Fassung 22) |
| `pruefen/test_claude.py` | `.claude/settings.json` mit den Rückfragen und dem SessionStart-Hook aus `claude-settings.json` |
| `db/last.sh`, `db/last.sql` | Datenbank-Last (Grundregeln „Datenbank-Last“): Fremdschlüssel ohne Index, oft ganz gelesene Tabellen; nur lesend, Exit 1 bei Befund; Gegenprobe `pruefen/test_last.py` |
| `db/leerlauf.py` | Leerlauf (Grundregel „Leerlauf“, Fassung 28): CPU je Container (Neustart während der Messung: ungültig, Exit 2) und Transaktionen, geschriebene und gelesene Zeilen je Datenbank, solange niemand die App benutzt; mit `--werkzeug` im Takt des Ausführers (`liste` jede Minute, `kennzahlen` alle 5 Minuten); nur lesend, Exit 1 bei Befund; Gegenprobe `pruefen/test_leerlauf.py` |
| `aktionen.json` | erlaubte GitHub Actions mit festem Commit |
| `claude-settings.json` | Pflichtteil von `.claude/settings.json`: Push, Tag, Release nur nach Rückfrage beim Betreiber; SessionStart-Hook `holen.sh --pruefen` |
| `release/` | Schritte des Release-Ablaufs (E38, E39): `release.py version` (auch: veröffentlichte Migrationen unverändert), `luecken.sh` (grype, vorher `zwischenspeicher.sh`: kein Zwischenspeicher der Paketverwaltung im Image, und `lizenzen.py`: keine GPL/AGPL-Python-Pakete im Image), `signieren.sh` und `signatur-pruefen.sh` (cosign keyless), `tag-setzen.sh`, `cosign-holen.sh`; feste Fassungen in `werkzeuge.env`; Vorlage `vorlage-release.yml` |
| `ui/ui-regeln.js` | gemeinsame Regeln der Oberflächen-Prüfung; Gegenprobe `ui/probe.sh` |
| `schutz.py` | Schutz vor JSON-Bomben (Fassung 57): `JsonSchutz` (JSON-Körper höchstens 1 MB, ohne Nullzeichen und einzelne Surrogate) und `fehler_422()` (422 ohne die Eingabe); wörtliche Kopie im Backend (`schutz` in `fene-app.json`), Gegenprobe `pruefen/test_schutz.py` |
| `kennzahlen.py` | Vertrag der Kennzahlen: `pruefen(ausgabe)` → Abweichungen (App-Test und Verwaltung, Fassung 33) |
| `ui/ladezeit.js` | Ladezeit im Browser (LCP, INP, CLS) an die eigene API, Kennzahl `ladezeit` (Fassung 33) |
| `ui/ui_zaehler.py` | Erinnerung ans große UI-Review nach Umfang seit `tools/ui-review-stand`: `ui_gemeinsam` in `fene-app.json` (globale Stile, App-Gerüst, Router, Grundbausteine) über 50 Zeilen, `ui_pfade` über 800 Zeilen (ohne Tests und `*.d.ts`), neues Playwright, 10 Releases mit Oberflächenänderung oder 60 Tage (SessionStart-Hook, `--zeigen`, `--erledigt`; Fassung 45) |
| `ui/fene_ui.py` | Aufruf aus Playwright: `regeln(page, optionen)`, `foto(page, pfad, touch)` (stellt die Touch-Nachbildung nach ganzseitigen Fotos wieder her), Prüfgrößen `GROESSEN`; großer Prüflauf in Teilen: `durchgaenge(rollen)`, `teil(name)`, `laden(page, url, ort)` (vorher `about:blank`, einmal wiederholt, dann hängende Seite = Befund); `hilfen(page, ort, touch)` öffnet jedes „?“ (`data-hilfe`/`data-hilfe-text`, Grundregeln 3.10); `durchklicken(page, laden, ort)` klickt jeden Knopf und meldet fehlende Wirkung, Wirkung unter dem Blickfeld, JS-Fehler, 4xx/5xx und still abgeschickte leere Formulare (eigene Nie-Wörter über `nie=`, eigene Leisten über `leisten=`); `wahlprobe(page, laden, ort)` wählt je Gruppe von Wahlknöpfen und je Auswahlfeld jede Möglichkeit und meldet „Wahl ohne Wirkung“ (Fassung 55; Vorgabe `ohne` Dialoge und Formulare, Feldwerte zählen mit, Fassung 56) |
| `ui/parallel.py` | großer Prüflauf in Teilen gleichzeitig: `python3 gemeinsam/ui/parallel.py [--hoechstens N] "ROLLEN=…" … -- <Befehl>`, Ausgabe in der Reihenfolge der Teile, Summe der Befunde; gleichzeitig höchstens 2 × `--kerne` (Demo-Server, Vorgabe 2) und Speicher / 600 MB |
| `ui/schriften.sh`, `ui/schriften.conf` | im Playwright-Container vor dem Lauf: DejaVu Sans für `system-ui` und `sans-serif` (die Schrift des Images ist zu schmal) |

## Was die App selbst hat
- `fene-app.json` im Wurzelordner (Angaben für die Prüfungen):
  ```json
  {
    "app": "gschafft",
    "changelog": {"datei": "CHANGELOG.md", "bereiche": ["Oberfläche", "Backend", "Betrieb", "Sicherheit"]},
    "versionen": [{"datei": "backend/pyproject.toml", "muster": "^version = \"(.+)\"$"}],
    "ci": {"pruefung": ".github/workflows/ci.yml", "release": ".github/workflows/images.yml"},
    "migrationen": "backend/alembic/versions",
    "werkzeug": {"datei": "deploy/gs", "kern_env": "GS_VERSION=0.0.0", "umgebung": {}}
  }
  ```
  `migrationen`: Ordner der Alembic-Migrationen (`null` ohne Datenbank). Optional `lizenzen`: abweichende Pfade
  `{"liste", "pyproject", "package", "lock"}` (Vorgabe nach stack.md). Optional `.lizenzen-ausnahmen` im
  Wurzelordner: je Zeile `paket  # Grund` für ein Python-Paket, das die Lizenzprüfung im Image sonst ablehnt.
  `versionen`: jede Stelle mit der Version (regulärer Ausdruck, mehrzeilig, eine Gruppe). `werkzeug.umgebung`:
  Umgebungsvariablen für die leere Testumgebung, `{H}` ist ihr Ordner.
- Optional `proben` in `fene-app.json` für `proben/proben.py` (Fassung 25):
  ```json
  "proben": {
    "api": "http://127.0.0.1:8001/api/v1",
    "openapi": "/openapi.json",
    "anmeldung": {"pfad": "/auth/anmelden/passwort",
                  "body": {"username": "{user}", "password": "falsch-{n}", "code": "000000"},
                  "bremse": {"adresse": 8, "konto": 40}},
    "schutzkopf": "X-Fa",
    "offen": ["/health", "/auth/abmelden"],
    "container": "fene-admin-api-1",
    "caddy": "http://127.0.0.1:8100",
    "max_anfrage_mb": 40
  }
  ```
  `api` ist die lokale API (Entwicklung, OpenAPI muss dort erreichbar sein); `body` die Anmeldung mit falschem
  Passwort, `{user}` und `{n}` setzt die Probe ein; `bremse` die Grenzen der App je Adresse und je Konto;
  `schutzkopf` der Kopf gegen fremde Formulare (`null` ohne); `offen` die Pfade (ohne `api`), die ohne Anmeldung
  2xx liefern dürfen; `container` für die Prüfung auf Neustart und Speichergrenze unter Last; `caddy` das Web-Image
  der App lokal wie in Produktion (für `gross` und `koepfe`, sonst übersprungen); `max_anfrage_mb` die Grenze im
  Caddyfile. Die Entwicklungs-API soll `X-Forwarded-For` übernehmen wie in Produktion (`--proxy-headers
  --forwarded-allow-ips=*`), sonst sind `raten` je Konto und `last` nicht prüfbar. `raten` sperrt die eigene Adresse
  15 Minuten – danach die API neu starten.
  Für die Proben mit Sitzung (Fassung 26) zusätzlich, je nach App:
  ```json
  "kopf": {"Host": "demo.gschafft.localhost"},
  "sitzung": {"pfad": "/auth/demo", "body": {"rolle": "buero"}},
  "hochladen": [{"name": "Profilbild", "pfad": "/ich/bild", "feld": "file", "felder": {}, "arten": ["bild"]},
                {"name": "Import", "pfad": "/import", "feld": "file", "arten": ["xlsx"]}],
  "fuellen": {"pfad": "/belege", "feld": "file", "mb": 15, "grenze_mb": 300},
  "formel": [{"eintragen": {"pfad": "/notizen", "methode": "POST", "body": {"text": "{formel}"}},
              "abrufen": "/export/stundenzettel.xlsx", "art": "xlsx"}]
  ```
  `kopf` geht an jede Anfrage (z. B. der Name der Demo hinter dem Caddy der App). `sitzung` meldet an (meist die
  Demo, die jeder Besucher hat), das Cookie gilt für die Proben mit Sitzung; ohne Demo eine Sitzung von Hand in
  `FENE_PROBE_COOKIE`. `hochladen`: jede Stelle, an der die App Dateien öffnet, mit den `arten` `bild`, `xlsx`,
  `pdf` (Bombe mit 400 Mio. Pixeln, Tabelle mit 1 GB entpackt, PDF mit einer Million Seiten, 1 GB Inhalt und
  Schleife im Seitenbaum); erwartet 4xx in unter 30 s und keinen Neustart. `fuellen`: Dateien zu `mb` MB, bis die
  App abweist, spätestens nach `grenze_mb` (Obergrenze der Ablage; danach die Demo zurücksetzen). `formel`: Text
  mit `{formel}` eintragen, Export (`xlsx` oder `csv`) abrufen; die Formel darf dort nur als Text stehen.
  Seit Fassung 27 (Vorschlag Gschafft):
  ```json
  "werte": {"person": {"pfad": "/beschaeftigte", "feld": "0.id"},
            "monat": {"zeit": "%Y-%m"},
            "freier_tag": {"pfad": "/beschaeftigte/{person}/monat", "feld": "days.[entries=].date"}},
  "hochladen": [{"name": "Belege", "pfad": "/beschaeftigte/{person}/belege/{monat}", "roh": true,
                 "oeffnet": false, "arten": ["pdf"]}]
  ```
  `werte` liest nach der Anmeldung Platzhalter für Pfade und Rümpfe, der Reihe nach (ein Wert darf frühere im Pfad
  nutzen); `feld` ist ein Pfad im JSON (`0.id`), `[x=]` nimmt das erste Element, dessen `x` leer ist; `zeit` ist das
  heutige Datum. `roh`: die Datei selbst als Rumpf statt eines Formulars (auch unter `fuellen`). `oeffnet: false`:
  die Stelle legt Dateien nur ab und öffnet sie nie – dann gilt dort Annehmen als ✓, die Grenze prüft `fuellen`.
  Vor den Bomben schickt die Probe bei `bild` und `pdf` eine harmlose Datei; weist die Stelle schon die ab, sind
  die Angaben falsch (z. B. Formular statt `roh`) und es gibt einen Befund statt eines ✓ ohne Aussage.
- `.claude/settings.json` (eingecheckt) mit mindestens den Rückfragen und dem SessionStart-Hook aus
  `claude-settings.json`.
- Ein Schritt in der CI-Prüfung: `python3 -m unittest discover -s gemeinsam/pruefen`; die Bedingung, die den
  Version-Commit überspringt, beginnt mit `github.workflow != '<Name>' ||` (sonst überspringt sie sich auch im
  Release-Ablauf, der die Prüfung aufruft).
- Den Release-Ablauf nach `release/vorlage-release.yml`; im Werkzeug vor dem Umstellen
  `gemeinsam/release/signatur-pruefen.sh <repo> <images …>` (Exit 1 abbrechen, Exit 3 warnen; mit
  `FENE_RELEASE_IMAGES` ist ein fehlendes cosign Exit 1) und dann die Fähigkeit `signatur`. Nach dem Pull vergleichen,
  ob lokal genau der geprüfte Digest liegt (Zeilen „Geprüft: <name>@<digest>“ gegen `docker image inspect -f
  '{{range .RepoDigests}}{{println .}}{{end}}'`), sonst abbrechen und nichts umstellen (Fassung 53; Vorbild
  `wie_geprueft` in `deploy/fa` der Verwaltung).
- Ihre eigenen Prüfungen und Regeln für alles, was nur sie betrifft.

## Übernehmen (Grundregel 12, E46)
Zu Beginn jeder Sitzung `gemeinsam/holen.sh --pruefen` (ruft der SessionStart-Hook auf). Gibt es eine neuere Fassung: `gemeinsam/holen.sh` (übernimmt
auch die „Gemeinsamen Regeln“ in `AGENTS.md` und zeigt die Aufgaben aus `AUFGABEN.md`), Aufgaben erledigen, Prüfungen
grün, committen („Gemeinsam: Fassung …“), Stand eintragen. Ohne Auftrag des Betreibers; Push und Release nach
Grundregel 11. Schlägt danach eine Prüfung fehl, behebt die App die Ursache in ihren eigenen Dateien – nicht in
`gemeinsam/`. Passt eine Regel nicht zur App: als Vorschlag melden.

## Stand für die App-Administration (Pflicht)
`docs/stand-app-administration.md` im Repo der App, aktuell nach jeder Übernahme, jedem Auftrag und jeder offenen
Freigabe. `tools/abgleich.py` der App-Administration liest sie; Rückmeldungen an den Betreiber nur noch, wenn er etwas
entscheiden muss. Feste Überschriften, Punkte als Liste:

```markdown
# Stand für die App-Administration
Aktualisiert: 2026-12-13
Fassung: 15
Grundregeln: 2.10

## Wartet auf Freigabe des Betreibers
- Push von 3 Commits (Fassung 15, …)

## Zuletzt erledigt
- Fassung 15 übernommen, Prüfungen grün

## Letzte Durchsicht
2026-12-14: 2 Befunde behoben, 1 wartet auf Freigabe (gemeinsam/DURCHSICHT.md)
```
Kurz halten (`test_stand.py`, Fassung 40): unter „Zuletzt erledigt“ nur das Neueste, höchstens 40 Zeilen; Älteres
löschen, es steht in git und im Changelog. Was dauerhaft gelten soll (Messwerte, Entscheidungen), gehört in die
eigene Doku der App, nicht in die Stand-Datei.

## Vorschläge an die App-Administration (Pflicht)
Findet eine App eine Lücke, einen Fehlalarm oder eine bessere Lösung in den gemeinsamen Teilen, den Grundregeln oder
den Verträgen, oder eine eigene Regel, die jede App treffen könnte:
1. Eintrag in `docs/vorschlaege-app-administration.md` der App (Vorlage unten). `tools/abgleich.py` der
   App-Administration liest diese Datei bei jedem Abgleich und zeigt offene Vorschläge an; eine eigene Rückmeldung
   an den Betreiber braucht es nicht.
2. Bis zur Entscheidung nichts in `gemeinsam/` ändern; eine Übergangslösung nur in eigenen Dateien.

```markdown
## 2026-12-10 – Kurzer Titel
Stand: offen
Betrifft: gemeinsam/ui/ui-regeln.js (oder Grundregel …, Schnittstelle …)
Anlass: was passiert ist (Befund, Version)
Vorschlag: was geändert werden soll, mit Gegenprobe (wie man sieht, dass es wirkt)
```
Die Entscheidung steht in `AUFGABEN.md` der nächsten Fassung (die App-Administration ändert nie etwas im Repo einer
App); die App trägt sie ein (`Stand: übernommen in Fassung n` oder `Stand: abgelehnt – Grund`). Entschiedene
Einträge löscht die App, sobald die Fassung übernommen ist; höchstens 5 bleiben stehen (`test_stand.py`).
