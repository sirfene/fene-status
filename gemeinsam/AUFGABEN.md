# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

## Fassung 52 (21.12.2026, Fehlalarme in `hilfen()`, `durchklicken()`, `erklaerabsatz`; Ausnahmen bei „Listen“)
Anlass: Vorschläge Pultnachbar und Gschafft vom 21.12. (Entscheidung des Betreibers 21.12.). Grundregeln 3.13.
- `fene_ui.hilfen()` rollt jedes „?“ zur Mitte (eine feste Reiterleiste unten verdeckte es sonst) und erzwingt am
  Ende ein neues Layout (WebKit meldete danach „wort“ am Absatz des „?“). `durchklicken()` erkennt `aria-checked`
  als gewählt. `erklaerabsatz` meldet nur in Karten und Leisten mit Bedienelementen (Feld, Knopf; Verweise zählen
  nicht), also nicht mehr Merkmalskarten einer Startseite. Gegenprobe: je ein Fall, der alte Code schlug an.
- „Listen“: keine Sortierung, wo die Reihenfolge der Inhalt ist; keine Suche und kein Sortieren bei Listen, die von
  Natur aus kurz bleiben; was mit der Nutzung wächst, braucht beides.
- **Pultnachbar:** Vorschläge als `Stand: übernommen in Fassung 52` eintragen; `scroll-padding-bottom` darf bleiben
  (hilft auch beim Springen per Tab); Programm, Stimmen, Mappe, Neuigkeiten bleiben wie sie sind.
- **Gschafft:** Vorschläge als übernommen eintragen; die Übergänge in `tools/ui-pruefung.py` entfernen (Layout nach
  jedem `hilfen()`, `ohne: {erklaerabsatz: …}` auf der Startseite) und prüfen, dass es bei 0 Befunden bleibt.
- **Alle:** eigene Listen gegen die Ausnahmen prüfen; nichts weiter umzubauen.

## Fassung 51 (21.12.2026, Statische Apps: „Listen“ und `durchklicken()`)
Anlass: Vorschlag der Statusseite vom 21.12. (Entscheidung des Betreibers 21.12.). Grundregeln 3.12, Abschnitt
„Statische Apps (E45)“: „Listen“ erst für bedienbare oder über eine Bildschirmseite wachsende Listen;
`durchklicken()` entfällt, solange die Seite keine Knöpfe hat.
- **Statusseite:** Vorschlag als `Stand: übernommen in Fassung 51` eintragen; Gegenprobe: keine Knöpfe in
  `index.html`, `status.js` erzeugt keine; UI-Prüfung 0 Befunde.
- **Alle anderen:** nichts zu tun außer holen (der Vermerk der Grundregeln wird 3.12).

## Fassung 50 (21.12.2026, Köder global ausblenden; Protokoll; Rückfragen)
Anlass: die drei zurückgestellten Punkte des Regelabgleichs, geprüft im Code der Apps (Entscheidung des Betreibers
21.12.). Grundregeln 3.11 („Köder“, neu „Protokoll“ und „Rückfragen nur vor nicht Umkehrbarem“), `DURCHSICHT.md`
um Protokoll, Rückfragen und Köder-Ausblendung ergänzt.
- **Gschafft – erst ab 22.12.** (der Betreiber stellt Gschafft am 21.12. einer Gemeinde vor; bis dahin nur
  Fassung 49): Köder-Datensatz und -Beschäftigte global ausblenden wie Pultnachbar (`models/users.py`:
  `do_orm_execute` mit `with_loader_criteria` für `Employee` und `AppUser`, Option `include_decoy` nur in
  `services/decoy.py` und dort, wo die Anmeldung das Köder-Konto als Treffer erkennen muss, z. B.
  `auth/service.py`). Danach `decoy.REAL`/`REAL_EMP` an den Abfragen entfernen. Stellen, an denen heute nur der
  Zufall der Daten schützt (Zählungen je Bereich, `personnel_count`, Namen je Maschine, Versand über
  `MonthClose`, Einladungen per Adresse), in `tests/test_koeder.py` mit einem Köder prüfen, der Bereich, Maschine
  und Monatsabschluss hat. Antwort der Anmeldung für das Köder-Konto unverändert (Test).
- **Pultnachbar:** nichts umzubauen (Vorbild); Durchsicht-Punkte ab der nächsten Durchsicht.
- **Alle:** Protokoll und Rückfragen in der nächsten Durchsicht (Januar) nach `DURCHSICHT.md`; neue Funktionen
  fragen ab jetzt nur vor nicht Umkehrbarem.

## Fassung 49 (21.12.2026, Erklärungen hinter „?“; Regelabgleich aller Apps)
Anlass: Vorschlag Gschafft vom 20.12. („?“ als Grundregel) und Abgleich der eigenen Regeln von Verwaltung,
Pultnachbar, Gschafft und Statusseite (Entscheidung des Betreibers 21.12.). Grundregeln 3.10, `holen.sh` übernimmt den
Wortlaut der „Gemeinsamen Regeln“ selbst.
- Neu in den Grundregeln: harte Regel 13 (keine echten Daten in Repo, Tests, Fotos); bei Stack: Tests rufen nie echte
  fremde Dienste, Farben nur über Variablen; Regressionsfall für jeden behobenen Fehler; keine fremden Dienste im
  Browser, CSP nie aufweichen; kleine Änderungen, CI ist ein Job; E59 mit Hauptknopf und Ausnahme „viele Felder →
  eigene Seite“; „Listen“ (Suche, Sortieren über Spaltenüberschrift bzw. Auswahlfeld, Gruppen ab vier
  Bedienelementen); „Erklärungen hinter ?“; „Nur Menschenlesbares“ (Apps); „Rückmeldung beim Speichern und Warten“;
  Oberflächen-Prüfung mit `hilfen()`, `durchklicken()` und optischem Vorschlag; Checkliste: mehrinstanzfähig.
- `gemeinsam/ui/fene_ui.py`: `hilfen(page, ort, touch)` (Vertrag: Knopf `data-hilfe` mit `aria-expanded` und Namen,
  offene Erklärung `data-hilfe-text`) und `durchklicken(page, laden, ort)` (Kern der Funktionsprobe der Verwaltung).
  `ui-regeln.js`: neue Regel `erklaerabsatz` (kleine Schrift, mehr als zwei Zeilen, am Handy drei, in einer Karte
  oder Leiste); `wort` lässt die Trefferfläche eines „?“ bis 12 px überstehen. Gegenprobe: 30 Regeln, 0 Abweichungen,
  dazu je Fehlerart des „?“ und des Durchklickens ein Fall.
- **Alle Apps mit Oberfläche:**
  1. „?“-Baustein auf den Vertrag umstellen (`data-hilfe`, `data-hilfe-text`, `aria-expanded`), Esc nur für die
     Erklärung (in der Erfassungsphase abfangen), 44 px Trefferfläche als echte Größe (ein `::after` außerhalb eines
     Knopfs treffen weder Chromium noch WebKit), kein `title` als Erklärung. In `ui-pruefung.py` je Seite
     `fene_ui.hilfen(page, ort, touch)` aufrufen, nur in Laptop und iPhone (halbiert die Laufzeit). Test: jedes „?“ hat einen Text, jeder Text wird benutzt.
  2. Graue Erklärsätze an Feldern hinter „?“ verlegen; die neue Regel `erklaerabsatz` zeigt, wo.
  3. `fene_ui.durchklicken()` in den großen Prüflauf (eigenen Nachbau ersetzen), Befunde beheben.
  4. Die übrigen neuen Grundregeln gegen den eigenen Stand prüfen (Listen, E59-Hauptknopf, Farben über Variablen,
     Fortschritt beim Warten, CSP, keine echten Daten); was dauert, unter „Wartet auf Freigabe“ mit Plan.
  5. Eigene Regeln in `AGENTS.md`, die jetzt in den Grundregeln stehen, streichen (nicht doppelt führen).
- **Gschafft:** Vorschlag vom 20.12. als übernommen eintragen; `Erkl.vue` auf den Vertrag umstellen und die eigene
  Prüfung `help_bubbles` durch `fene_ui.hilfen()` ersetzen. „Listen einheitlich“ und „Mehrinstanzfähig“ stehen jetzt
  in den Grundregeln.
- **Pultnachbar:** „?“-Baustein neu (bisher keiner), Erklärsätze dahinter; `tools/ui-durchklicken.py` auf
  `fene_ui.durchklicken()` umstellen. „Bedienleisten gruppieren“, Fortschritt, Adapter und Regressionsfälle stehen
  jetzt in den Grundregeln; „Symbole statt Textzeichen“ bleibt eigene Regel.
- **Statusseite:** übernehmen; die CSP-Regel steht jetzt in den Grundregeln, „?“ nur, falls ein Begriff Erklärung braucht.

## Fassung 48 (20.12.2026, text-neben: Statusmeldungen ausgenommen)
Anlass: Vorschlag Pultnachbar vom 20.12. (großer Prüflauf mit Playwright 1.66.1: Ladeanzeige des Notenpults
`<p role="status">` als „Erklärtext neben Bedienelement“ gemeldet). Grundregeln unverändert 3.9.
- `gemeinsam/ui/ui-regeln.js`, Regel `text-neben`: Absätze in oder mit `role="status"`/`role="alert"` sind
  Rückmeldung, kein Erklärtext. Gegenprobe `probe.sh` mit Statusmeldung neben einem Knopf (kein Befund; ohne die
  Ausnahme gemeldet), der Fall aus dem Einrichtungsassistenten wird weiter gefunden: 29 Regeln, 0 Abweichungen.
- **Pultnachbar:** Übergang in `tools/ui-pruefung.py` (`.pult-loading` unter `ignorieren` für `text-neben`)
  entfernen; Vorschlag vom 20.12. als übernommen eintragen.
- **Alle anderen:** nur übernehmen.

## Fassung 47 (20.12.2026, Werkzeug nimmt an, was die Verwaltung schickt)
Anlass: Anlegen einer Gemeinde in Gschafft scheiterte an `--art kapelle` (Fassung 45). `test_werkzeug.py` prüfte nur,
dass das Werkzeug Falsches ablehnt, nicht, dass es die echten Aufrufe der Verwaltung annimmt. Gefährdet ist so alles,
was für eine App noch nie über die Verwaltung lief (Umzug, erster Admin, Admin-Zugang, Anhalten). Grundregeln
unverändert 3.9.
- Neu `gemeinsam/auftraege.json`: jeder Aufruf, wie der Ausführer ihn aus den Angaben der Verwaltung baut (Arten
  `kunde` und `test`, Name mit Umlauten und Klammern, Mail, `--host`, `deploy --nur` …). Die Verwaltung hält die Liste
  gleich mit dem Ausführer (`backend/tests/test_ausfuehrer_script.py`).
- Vertrag „Nur prüfen“ (`docs/ausfuehrer-schnittstelle.md`, Abschnitt Auftragsarten): mit `FENE_NUR_PRUEFEN=1`
  prüft das Werkzeug Befehl und Angaben wie sonst (ungültig → Exit 2) und endet dann mit Exit 0 – bevor es die
  `.env` des Kerns liest, die Instanz sucht oder etwas aufruft.
- `test_werkzeug.py`: neue Prüfung `test_angaben_der_verwaltung` – jeder Aufruf aus `auftraege.json` (die mit
  `merkmal` nur, wenn `faehigkeiten` es nennt) mit `FENE_NUR_PRUEFEN=1`: Exit 0, nichts aufgerufen. Läuft unter Linux
  (CI, `sh gemeinsam/pruefen/container.sh`). Bekommt eine App nur bestimmte Aufträge, beschränkt
  `"werkzeug": {"auftraege": [...]}` in `fene-app.json` die Liste (die Verwaltung selbst: nur `update`).
- **Alle Apps mit Werkzeug (Pultnachbar, Gschafft):** `FENE_NUR_PRUEFEN=1` im Werkzeug einbauen – je Befehl nach dem
  Prüfen der Angaben `[ -z "${FENE_NUR_PRUEFEN:-}" ] || exit 0`, vor `.env`, Instanz-Suche und jedem Aufruf. Die neue
  Prüfung zeigt, wo es fehlt (heute: Abbruch an `PN_DOMAIN`/`GS_DOMAIN`, `FENE_WIEDERHERSTELLUNG` oder „Instanz gibt
  es nicht“). Lehnt euer Werkzeug einen Aufruf aus `auftraege.json` als ungültig ab (z. B. `--host` einer fremden
  Domain, Name mit Klammern), nicht die Liste ändern, sondern melden: dann passt der Vertrag nicht. Release und
  Update der Instanzen (das Werkzeug kommt mit dem Release auf den Server).
- **Statusseite:** nichts (kein Werkzeug).

## Fassung 46 (20.12.2026, Werkzeug-Versionen setzt holen.sh; Playwright 1.66.1)
Anlass: Meldung „Werkzeug: Playwright 1.66.1 ist erschienen“ der Verwaltung (20.12.) und Frage des Betreibers, ob es
ohne Handarbeit in jeder App geht. Grundregeln unverändert 3.9.
- Neu `gemeinsam/werkzeuge.py`: `--setzen` hebt Playwright und uv (Image und pip) in Skripten, Dockerfiles, CI und
  `AGENTS.md` auf die Vorgabe aus `werkzeuge.json`; ohne Schalter nennt es Abweichungen. `holen.sh` ruft es nach dem
  Kopieren selbst auf. Ab jetzt ändert keine App bei einem neuen Werkzeug etwas von Hand; `test_werkzeuge.py` fängt
  nur noch, was danach von Hand dazukam. Changelog und Doku ändert es nicht (Verlauf).
- Playwright 1.66.1 (Patch: Node des Treibers 26.15.1, Chromium 161.0.8219.4, Firefox 162.0.1, WebKit 27.2, keine
  geänderten Schnittstellen). `probe.sh`: 29 Regeln, 0 Abweichungen; UI-Prüfung der Verwaltung: 0 Befunde.
- **Alle Apps:** `holen.sh` hat die Stellen schon gehoben (Ausgabe „Werkzeuge auf … gehoben: …“). Befehle mit
  Version in eurer Doku außerhalb von `AGENTS.md` einmalig durch den Hinweis „Version aus
  `gemeinsam/werkzeuge.json`“ ersetzen, damit dort keine veralten. UI-Prüfung laufen lassen; großer Prüflauf in
  Teilen vor dem Push (`stack.md` 13, neuer Browser), Abweichungen melden. Committen mit der Fassung.

## Fassung 45 (20.12.2026, neutrale Art „kunde“ beim Anlegen; großes UI-Review nach Umfang)
Anlass: Vorschläge Gschafft vom 20.12. (Anlegen einer Gemeinde aus der Verwaltung scheiterte: „Kunde“ schickte
`--art kapelle`, den Wert von Pultnachbar) und Pultnachbar vom 19.12. (großer Prüflauf nach Umfang statt nach jedem
fünften Release). Grundregeln 3.9 („Oberflächen-Prüfung“).
- Vertrag (`docs/ausfuehrer-schnittstelle.md`, `liste`/`art`): Für Kunden schickt die Verwaltung bei `anlegen` und
  `uebernehmen` den neutralen Wert `kunde`. Jedes Werkzeug nimmt `--art kunde` an und setzt dafür seine eigene
  Kunden-Art ein; `liste` meldet weiter die eigene Art (`kapelle`, `gemeinde` …). `test`, `demo`, `betrieb` bleiben.
- Die Verwaltung schickt `kunde` ab 1.40.0. Bis eine App ihr Werkzeug mit `kunde` ausgeliefert hat, dort keine
  Instanz der Art „Kunde“ anlegen (Gschafft kann es seit 0.39.2).
- **Alle Apps:** Werkzeug nimmt bei `anlegen` und `uebernehmen` `--art kunde` an (eigene Kunden-Art), Test dazu;
  Release und Update aller Instanzen, dann im Stand „Fassung 45 ausgeliefert“ eintragen.
- `gemeinsam/ui/ui_zaehler.py` erinnert nach Umfang statt nach fünf Releases (Grundregeln 3.9): `ui_gemeinsam` über 50
  Zeilen, `ui_pfade` über 800 Zeilen (Tests, `*.d.ts`, Versionsdateien zählen nicht), neues Playwright, 10 Releases mit
  Oberflächenänderung oder 60 Tage; die Ausgabe nennt den Grund. Nachgerechnet je Release (je die letzten 20): über 800
  Zeilen nur Pultnachbar 2.97.2 (1711), sonst höchstens rund 600 (Umbauten), kleine Korrekturen unter 100.
- **Alle Apps (UI-Review):** in `fene-app.json` `"ui_gemeinsam": [...]` mit den gemeinsamen Dateien der Oberfläche
  (globale Stile, App-Gerüst, Router, Navigation, Dialog-/Leisten-Grundbaustein; Statusseite: ihre CSS-Datei);
  `python3 gemeinsam/ui/ui_zaehler.py --zeigen` einmal laufen lassen. Je Release weiter gezielt prüfen: alle Seiten
  mit der UI-Prüfung, dazu Klicks auf die geänderten Knöpfe und Dialoge.
- **Pultnachbar:** `pn`: `kunde` → `kapelle`. Vorschlag vom 19.12. als übernommen eintragen.
- **Gschafft:** schon erledigt (`art_kunde`, 0.39.2). `kapelle` als Übergang darf weg, sobald die Verwaltung 1.40.0
  läuft. Vorschlag vom 20.12. als übernommen eintragen.

## Fassung 44 (18.12.2026, parallel.py schließt die Ablage)
Anlass: Vorschlag Pultnachbar vom 18.12. (ResourceWarning „unclosed file“ je Teil in den Prüfungen). Grundregeln
unverändert 3.8.
- `gemeinsam/ui/parallel.py` liest die Ausgabe jedes Teils mit `with open(…)`. Gegenprobe: `python3 -X dev -m
  unittest discover -s gemeinsam/pruefen` vorher 16 ResourceWarnings, jetzt keine.
- **Alle Apps:** nur übernehmen, nichts weiter zu tun.
- **Pultnachbar:** Vorschlag vom 18.12. als übernommen eintragen.

## Fassung 43 (18.12.2026, uv 0.14.0)
Anlass: Meldung „Werkzeug: uv 0.14.0 ist erschienen“ der Verwaltung (18.12.). Grundregeln unverändert 3.8.
- `gemeinsam/werkzeuge.json`: uv 0.14.0 (Playwright bleibt 1.66.0). Die Breaking Changes von 0.14 betreffen keine
  App (geprüft in allen drei Repos: kein `--system`, `--isolated`, `--virtual`, `native-tls`, `exclude-newer`,
  keine Skripte mit Inline-Metadaten). In der Verwaltung: Image gebaut, `uv lock --check` ohne Änderung, Tests grün.
- **Alle Apps:**
  - Alle Stellen, die `test_werkzeuge.py` nennt, auf `ghcr.io/astral-sh/uv:0.14.0` bzw. `uv==0.14.0` heben (auch
    Befehle in `AGENTS.md` und Doku, die die Prüfung nicht liest).
  - API-Image lokal bauen, darin `uv lock --check`; ändert uv die `uv.lock` (neue `revision`), die geänderte Datei
    mit committen – ältere uv-Fassungen schreiben sie danach nicht mehr (darum überall gleich).
  - Backend-Tests und CI grün. Playwright ist unverändert: kein großer Prüflauf nötig.

## Fassung 42 (17.12.2026, Playwright 1.66 im Container: --shm-size, channel chromium)
Anlass: Vorschläge vom 17.12. nach Fassung 41 von Pultnachbar (Chromium stürzt im großen Prüflauf ab) und Gschafft
(Passkey-Test). Grundregeln unverändert 3.8.
- `gemeinsam/pruefen/test_browser.py`: jedes `docker run` des Playwright-Images braucht jetzt auch `--shm-size`
  (`--shm-size=1g`; Docker gibt sonst 64 MB `/dev/shm`, Chromium 1.66 stürzt damit ab – „Page crashed“). Nicht
  `--ipc=host` (teilt den IPC-Namensraum mit dem Host). `probe.sh` und der Beispielaufruf in `schriften.sh` so.
- `gemeinsam/LIESMICH.md` (Zeile `test_werkzeuge.py`): die „headless shell“, die Playwright ab 1.49 headless
  startet, beachtet `--unsafely-treat-insecure-origin-as-secure` nicht; für Passkeys o. Ä. ohne TLS
  `channel="chromium"` (gegengeprüft im Image `v1.66.0-noble`: `isSecureContext` ohne false, mit true). Dazu der
  Hostname `web` aus Fassung 41.
- `stack.md` 13: Hebt eine Fassung Playwright, lässt jede App vor dem Push ihren großen Prüflauf in Teilen laufen und
  meldet Abweichungen. `parallel.py` bleibt bei 600 MB je Teil (`/dev/shm` zählt nur, soweit belegt, und ist im
  Speicher des Teils schon enthalten).
- **Alle Apps:** `--shm-size=1g` an jedes `docker run` des Playwright-Images (die Prüfung nennt die Stellen);
  Browserprüfungen mit `--unsafely-treat-insecure-origin-as-secure` auf `channel="chromium"` umstellen, falls es
  welche gibt.
- **Pultnachbar:** den vollen großen Prüflauf in 4 Teilen mit `--shm-size=1g` abschließen; braucht ein Teil
  merklich mehr als 600 MB, melden. Vorschlag vom 17.12. (Abstürze, `--shm-size`) als übernommen eintragen.
- **Gschafft:** Vorschlag vom 17.12. („headless shell“) als übernommen eintragen.

## Fassung 41 (17.12.2026, Werkzeuge in einer Version: Playwright 1.66.0, uv 0.13.17)
Anlass: Vorschlag Gschafft vom 17.12. (`laden()`: JS-Fehler auf `about:blank` in WebKit). Ursache ist Playwright
1.46: dort wirft die Sperre für Service Worker auf `about:blank` und `data:`-Seiten (gemessen; ab 1.49 nicht mehr).
Statt Fehler zu filtern, gilt jetzt eine Version für alle, immer die neueste (`stack.md` 13). Grundregeln
unverändert 3.8.
- Neu `gemeinsam/werkzeuge.json` (Playwright 1.66.0, uv 0.13.17) und `gemeinsam/pruefen/test_werkzeuge.py`: jede
  Versionsangabe von Playwright (Image, `pip`) und uv (Image, `pip`) in `*.sh`, `*.py`, `*.yml`, `*.toml` und
  Dockerfiles muss dazu passen. `gemeinsam/ui/probe.sh` läuft mit 1.66.0 (29 Regeln, 0 Abweichungen).
- `gemeinsam/DURCHSICHT.md`: Python wie npm – `uv lock --upgrade`, Updates ohne Hauptversionssprung gleich.
- **Alle Apps:**
  - Alle Stellen, die die Prüfung nennt, auf `mcr.microsoft.com/playwright/python:v1.66.0-noble` und
    `playwright==1.66.0` bzw. uv 0.13.17 heben (auch Befehle in `AGENTS.md` und Doku, die die Prüfung nicht liest).
    `pip install` geht im Image `noble` wie bisher.
  - **Hostname `web`:** Chromium 1.66 lenkt `http://web:…` auf HTTPS um (`ERR_SSL_PROTOCOL_ERROR`). Ruft eure
    UI-Prüfung die Entwicklung im Docker-Netz unter `web` auf, den Containernamen nehmen (Verwaltung:
    `http://fene-admin-web-1:5174`, in Vite `allowedHosts` eintragen).
  - Danach eure UI-Prüfung und den großen Prüflauf einmal laufen lassen; neue Befunde durch den neuen Browser beheben
    oder melden. API-Image lokal bauen (neues uv).
  - In der nächsten Durchsicht `uv lock --upgrade` (Pultnachbar liegt bei fastapi, uvicorn, cryptography,
    pydantic-settings und httpx2 eine kleine Version zurück).
- **Gschafft:** zusätzlich die Übergangslösung in `tools/ui-pruefung.py` (`watch`, Fehler auf `about:blank`
  überspringen) entfernen. Vorschlag vom 17.12. eintragen als
  `Stand: abgelehnt – Ursache behoben: eine Playwright-Version für alle (Fassung 41)`.

## Fassung 40 (17.12.2026, Stand- und Vorschlagsdatei kurz halten)
Anlass: Aufräumen (Betreiber 17.12.); die Stand-Dateien hatten bis zu 200 Zeilen unter „Zuletzt erledigt“, die
Vorschlagsdateien bis zu 27 entschiedene Einträge. Grundregeln unverändert 3.8.
- Neue Prüfung `gemeinsam/pruefen/test_stand.py`: „Zuletzt erledigt“ in `docs/stand-app-administration.md`
  höchstens 40 Zeilen, in `docs/vorschlaege-app-administration.md` höchstens 5 entschiedene Einträge (Stand nicht
  „offen“). Vorgaben in `gemeinsam/LIESMICH.md`.
- **Alle Apps:** unter „Zuletzt erledigt“ nur das Neueste behalten (etwa die letzten zwei, drei Fassungen und
  Releases), Älteres löschen – es steht in git und im Changelog. Was dauerhaft gelten soll (z. B. Messwerte der
  Kapazitätsprobe, Begründungen), vorher in die eigene Doku übernehmen, falls es dort noch fehlt. In der
  Vorschlagsdatei entschiedene Einträge löschen bis auf die neuesten (höchstens 5); offene bleiben.

## Fassung 39 (17.12.2026, Regel „versetzt“, laden() wiederholt)
Anlass: Vorschläge Pultnachbar vom 17.12. (nach Fassung 38). Grundregeln 3.8: nur gestrafft, nichts Neues
(„Oberflächen-Prüfung“: Prüflauf in Teilen und Statusleiste kürzer, der widerlegte Satz zum Verwischen unter iOS
entfällt). Aufgaben der Fassungen 33–37 liegen jetzt im Archiv der App-Administration.
- Neue Regel `versetzt` in `gemeinsam/ui/ui-regeln.js`: Texte nebeneinander in einer Flex-Zeile mit versetzter
  Grundlinie (z. B. ein gestreckter Knopf neben einem Link); nur einzeiliger eigener Text gleicher Schriftgröße,
  Knöpfe bzw. Felder unter sich prüft weiter `felder-versetzt`. Gegenprobe mit Korrektur `align-items: baseline` und
  zweizeiligem Namen neben einer einzeiligen Angabe.
- `fene_ui.laden()` lädt vorher `about:blank` (laufende Downloads der vorigen Seite zählen nicht mehr) und wiederholt
  bei einer Zeitgrenze einmal (`versuche=2`), erst dann der Befund „Laden ging nicht“.
- **Alle Apps mit Oberflächen-Prüfung:** neue Befunde von `versetzt` beheben (meist `align-items: baseline` an der
  Zeile), unpassende unter `ohne` mit Grund und melden. Gegenprobe „parallel = nacheinander“ vergleicht die Befunde
  außer „Laden ging nicht“.
- **Pultnachbar:** eure eigene Regel „Text in einer Zeile versetzt“ in `tools/ui-pruefung.py` entfernen (jetzt
  gemeinsam); Vorschläge vom 17.12. („versetzt“, `laden()`) als übernommen eintragen.

## Fassung 38 (17.12.2026, großer Prüflauf in Teilen, Abstände als App, Worktrees)
Anlass: Vorschläge Pultnachbar vom 16. und 17.12. (E60). Neu: Grundregeln 3.7 – Konvention „Oberflächen-Prüfung“
(großer Prüflauf in Teilen; erster Inhalt der obersten Leiste 0,5 rem unter der Statusleiste; Leiste unten nur
`max(0px, inset − 1,75 rem)`). Neu in `gemeinsam/ui`: `fene_ui.durchgaenge()`, `fene_ui.teil()`, `fene_ui.laden()`
und `parallel.py` mit fester Obergrenze (2 × Kerne des Demo-Servers, `--kerne`, und Speicher / 600 MB; Test
`test_parallel.py`, Gegenprobe für `laden()` in `probe.py`). Regel `text-neben` überspringt offene Dialoge und
fixierte Leisten. `gemeinsam/pruefen/container.sh` läuft auch in einem Git-Worktree.
- **Alle Apps mit Oberflächen-Prüfung (Pultnachbar, Gschafft, Statusseite):**
  - Den großen Prüflauf auf `fene_ui.durchgaenge()`/`teil()` umstellen, Seitenaufrufe über `fene_ui.laden()`; eure
    Aufruf-Skripte geben `ROLLEN`, `GROESSEN` und `TEIL` an den Container weiter (`docker run -e …`), damit
    `parallel.py` sie aufteilen kann. Wo es Rollen und Anmeldung gibt: je Rolle einmal anmelden, Sitzung weiter
    nutzen. Ein kurzer Lauf mit `parallel.py` in zwei Teilen muss dieselben Befunde zeigen wie nacheinander.
  - Statusseite: keine Rollen – `durchgaenge(["gast"])` reicht; `laden()` übernehmen.
  - Pultnachbar: eure Übergänge (`ROLLEN`, `GROESSEN`, `TEIL` in `tools/ui-durchklicken.py`, Befund bei hängender
    Seite) durch die gemeinsamen ersetzen, die Messung „30 statt 130 Minuten“ als Ergebnis eintragen; Vorschläge vom
    16. und 17.12. als übernommen eintragen (Abstand oben: 0,5 rem, 0,25 rem erst nach Messung mit Dynamic Island;
    Lastausgleich: feste Obergrenze statt Selbstbremsung; `text-neben`: übernommen, euer Teleport darf bleiben).
- **Pultnachbar und Gschafft:** Abstände als App angleichen – erster Inhalt der obersten Leiste 0,5 rem unter
  `env(safe-area-inset-top)` (bisher bei beiden 1,25 rem), Leiste unten `padding-bottom: max(0px,
  calc(env(safe-area-inset-bottom) - 1.75rem))`. Pultnachbar: die Testseite `/abstand-test.html` darf als Vorlage
  bleiben (nicht in Kundeninstanzen ausliefern, sonst entfernen).

## Ältere Fassungen
Bis Fassung 37 von allen Apps erledigt (Stand 17.12.2026; Aufgaben in `docs/archiv/aufgaben-14-32.md` und
`docs/archiv/aufgaben-33-37.md` der App-Administration). Eine neue App übernimmt alles über die Checkliste in
`docs/app-grundregeln.md` und braucht die alten Aufgaben nicht.
