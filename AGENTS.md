# AGENTS.md – Regeln für Coding-Agenten

## Projekt in einem Satz
Statusseite von Feneberg IT (status.feneberg-it.de): zeigt je App, ob sie erreichbar ist, geplante Wartungen und
vergangene Meldungen. Statische App nach E45 (GitHub Pages, kein Server, kein Release-Ablauf).

## Gemeinsame Teile
- `gemeinsam/LIESMICH.md`: gemeinsame Teile aller Fene-Apps (wörtliche Kopie aus `~/fene-apps/app-admin`, nie hier
  ändern; erneuern mit `gemeinsam/holen.sh`, Aufgaben je Fassung in `gemeinsam/AUFGABEN.md`), Angaben in
  `fene-app.json`; Vorschläge in `docs/vorschlaege-app-administration.md`.
- Stand für die App-Administration: `docs/stand-app-administration.md`, aktuell nach jeder Übernahme, jedem Auftrag
  und jeder offenen Freigabe.
- Prüfung: `python3 -m unittest discover -s gemeinsam/pruefen` oder `sh gemeinsam/pruefen/container.sh`.

## Gemeinsame Regeln
Quelle: fene-app-admin `docs/app-grundregeln.md`, Fassung 2.17 (13.12.2026). Wörtlich übernommen; Änderungen nur
dort und per Auftrag hierher. Für diese App gilt besonders der Abschnitt „Statische Apps (E45)“.

<!-- gemeinsame-regeln:anfang -->
Pflichtlektüre vor Änderungen am Betrieb, am Stack oder an der Sicherung: die vier Dokumente oben in
`~/fene-apps/app-admin/docs/` (nur lesen; ändern nur dort).

### Harte Regeln
1. **Behaupte nie, dass etwas funktioniert, ohne es ausgeführt zu haben.**
2. **Architektur nicht eigenmächtig ändern.** Keine neuen Dienste, Container, Frameworks oder Datenbanken. Wenn du
   glaubst, es sei nötig: aufhören und als Vorschlag formulieren.
3. **Keine Secrets** in Code, Tests, Fixtures, Doku oder Logs. Konfiguration nur über die Settings der App (`.env`).
   Schlüssel je App und Server getrennt.
4. **Datenmodell nur über Alembic-Migrationen.** Bestehende Migrationen nie ändern. Ein Test stellt sicher, dass
   Modelle und Migrationen zusammenpassen. Der Release-Ablauf scheitert, wenn eine schon veröffentlichte Migration
   (Stand des letzten Tags) geändert oder gelöscht ist (`gemeinsam/release/release.py`, Fassung 7).
5. **Lizenzen:** Alle Apps sind proprietär. Erlaubt sind Abhängigkeiten unter freizügiger Lizenz (MIT, BSD, Apache,
   ISC …), LGPL und MPL-2.0 als unveränderte Bibliothek. Keine GPL/AGPL-Bibliothek, kein übernommener GPL/AGPL-Code;
   eigenständige GPL/AGPL-Programme im Image nur unverändert und als eigener Prozess (z. B. BusyBox, Ghostscript). Jede
   neue Abhängigkeit mit Lizenz und Zweck in `docs/lizenzen.md`, Lizenzhinweise der Oberfläche in einer
   Drittlizenzen-Datei. Geprüft ab Fassung 7: `gemeinsam/pruefen/test_lizenzen.py` (Pakete der Oberfläche, direkte
   Abhängigkeiten in der Liste) und im Release-Ablauf die Python-Pakete im Image (`release/lizenzen.py`; Ausnahme
   mit Grund in `.lizenzen-ausnahmen`). Programme außerhalb von Python (apk/apt) prüft das nicht.
6. **Anmeldung:** Passwörter, Session- und Einmal-Tokens nie loggen und nie im Klartext speichern (nur Argon2id bzw.
   SHA-256). Login-Fehlermeldungen verraten nicht, ob ein Konto existiert. Mails mit Anmelde- oder Einladungslinks
   liegen nur bis zum Versand im Ausgangskorb; scheitert der Versand endgültig, wird der Text sofort geleert (Betreff und Empfänger dürfen für die Fehleranzeige bleiben).
7. **Personendaten bleiben in der App.** Nach außen (Kennzahlen, Meldungen, Aufträge, Protokolle) gehen nur Zahlen
   und Zustände, nie Namen, Mail-Adressen oder Inhalte.
8. **Betrieb nur über die Ausführer-Schnittstelle und den Betreiber-Vertrag.** Feste Befehle mit geprüften Angaben,
   nie eine allgemeine Auftragsart (Befehlszeilen, Skripte, Pfade). Immer mehrere Server annehmen: kein `docker exec`
   von außen, kein gemeinsames Docker-Netz, keine gemeinsame Datenbank.
9. **Gemeinsame Teile nie in der App ändern** (`gemeinsam/`, Wortlaut dieser Regeln). Sie laufen in der CI mit
   (`python3 -m unittest discover -s gemeinsam/pruefen`); schlägt eine Prüfung fehl, wird die Ursache in den eigenen
   Dateien behoben, nicht die Prüfung.
10. **Verbesserungen melden ist Pflicht.** Lücke, Fehlalarm oder bessere Lösung in den gemeinsamen Teilen, diesen
    Regeln oder den Verträgen – oder eine eigene Regel, die jede App treffen könnte: Eintrag in
    `docs/vorschlaege-app-administration.md` (Vorlage in `gemeinsam/LIESMICH.md`) und ein Abschnitt „Vorschlag an die
    App-Administration“ in der Rückmeldung an den Betreiber. Bis zur Entscheidung nur eine Übergangslösung in eigenen
    Dateien.
11. **Regeln mit Kosten oder Außenwirkung sind technisch abgesichert**, nicht nur notiert: Push, Tag und Release
    fragen über `.claude/settings.json` (Pflichtteil `gemeinsam/claude-settings.json`) beim Betreiber nach; Changelog,
    Versionen, CI- und Release-Regeln prüft `gemeinsam/pruefen`. Eine Sperre nie umgehen (auch nicht mit anders geschriebenen
    Befehlen) und nie aus `.claude/settings.json` entfernen. Findet ein Agent eine Regel ohne Sperre, schlägt er eine
    vor (Regel 10).
12. **Gemeinsame Teile selbst übernehmen, Stand als Datei** (E46). Zu Beginn jeder Sitzung
    `gemeinsam/holen.sh --pruefen` (ruft der SessionStart-Hook aus `gemeinsam/claude-settings.json` selbst auf);
    gibt es eine neuere Fassung, ohne Auftrag `gemeinsam/holen.sh` (übernimmt auch diesen Abschnitt in `AGENTS.md`),
    die angezeigten Aufgaben aus `gemeinsam/AUFGABEN.md` selbst erledigen, Prüfungen grün, committen „Gemeinsam:
    Fassung …“. Nur kritische Entscheidungen (Architektur, Verträge, Daten löschen, Kosten, Sicherheit lockern)
    kommen unter „Wartet auf Freigabe“. Den eigenen Stand führt die App in `docs/stand-app-administration.md`
    (Vorlage in `gemeinsam/LIESMICH.md`): übernommene Fassung, was auf Freigabe wartet, was zuletzt erledigt ist.
    Der Betreiber bekommt nur noch, was er entscheiden muss. Die App-Administration veröffentlicht neue Fassungen
    möglichst gesammelt; mehrere am Tag sind möglich, jede App übernimmt einfach die neueste. Eine Fassung, die nichts
    Ausgeliefertes ändert (nur `gemeinsam/`, Prüfungen, Doku, CI), braucht **kein eigenes Release**: Changelog unter
    „Unveröffentlicht“, Push gesammelt mit der nächsten Änderung (spart Actions-Minuten); ein Release erst, wenn sich
    etwas ändert, das die Nutzer bekommen, oder eine Aufgabe es ausdrücklich verlangt (Sicherheit).

### Konventionen
- **Stack** nach `stack.md`: Python mit Typannotationen, FastAPI, PostgreSQL, SQLAlchemy 2 (`Mapped[...]`),
  Pydantic 2, psycopg 3, Vue 3 mit TypeScript; `ruff`, `pytest`, `vitest`. API unter `/api/v1`, Geschäftslogik in
  `services/`, Router ohne SQL. Hauptversionen für alle gleich, gehoben nur gemeinsam.
- **Sparsam mit RAM** (`stack.md` 9): ein uvicorn-Prozess, Testumgebung und Demo können ruhen.
- **Datenbank-Last:** Was regelmäßig läuft (Worker, Zeitgeber, Abfragen der Oberfläche, Kennzahlen, Meldungen),
  liest über einen Index und schreibt nur, was sich geändert hat; Listen ohne Abfrage je Zeile. Prüfen mit
  `gemeinsam/db/last.sh` (nur lesend) lokal nach Änderungen an Abfragen oder Migrationen. Auf dem Server misst die
  wöchentliche Server-Prüfung jede Datenbank (Bereich „Datenbank“ in der App-Administration). Befunde selbst beheben.
- **Leerlauf** (Lastprüfung 13.12.2026): Ohne Benutzer tut eine Instanz fast nichts. Worker fragen höchstens alle
  5 Sekunden mit einer Abfrage über einen Index und schreiben dabei nichts; was seltener nötig ist (Zeitpläne,
  Aufräumen), läuft nach der Uhr, nicht bei jedem Durchlauf. Erledigte Hintergrundaufträge werden nach einer Frist
  gelöscht. Die Oberfläche fragt in Abständen nur, solange die Seite sichtbar ist. Healthcheck und Werkzeug nach
  `stack.md` 11 (kein Programmstart in den Containern für `liste`). Prüfen mit `gemeinsam/db/leerlauf.py` gegen die
  lokal laufende Demo bis „0 Befunde“ (in der Durchsicht und nach Änderungen an Worker, Zeitgebern oder Werkzeug).
- **Eingaben von außen** (Angriffsproben 12.12.2026, `docs/angriffe.md`): Was hochgeladen wird, darf den Speicher
  nicht sprengen, auch wenn die Datei klein ist. Caddy begrenzt Anfragen nach der größten echten Anfrage
  (`gemeinsam/pruefen/test_caddy.py`). Bilder: Pixelzahl vor dem Dekodieren prüfen (Pillow `Image.open` liest nur
  den Kopf), entpackt höchstens ein Drittel der Speichergrenze des Containers; JPEG mit `draft` verkleinert laden.
  Archive und XLSX: entpackte Größe aus dem Inhaltsverzeichnis prüfen, bevor sie geöffnet werden. Tabellen-Exporte:
  Text, der mit `=`, `+`, `-`, `@`, Tab oder Zeilenumbruch beginnt, nie als Formel schreiben. Demo: die Konten der
  Demo lassen sich dort nicht sperren oder ändern. Hochladen hat eine Obergrenze je Instanz (in der Demo klein),
  sonst füllt ein Besucher die gemeinsame Platte des Servers; die Belegung meldet `kennzahlen` als `uploads`
  (Ausführer-Schnittstelle), die App-Administration warnt ab 80 %.
- **Anmeldung unter Last** (Angriffsprobe 12.12.2026): Ein Passwortvergleich mit Argon2 braucht 64 MB, auch für
  unbekannte Konten. Gleichzeitige Vergleiche begrenzen (z. B. höchstens einer je Prozess, sonst 429), die Bremse
  gilt auch je IP-Adresse und wird vor dem Vergleich geprüft, nicht erst nach dem Fehlversuch.
- **Durchsicht:** einmal im Monat (erste Sitzung im Monat) und vor größeren Releases die Liste
  `gemeinsam/DURCHSICHT.md` selbst abarbeiten: aufräumen, Programmstruktur, Last, Sicherheit, Kosten. Gefahrloses
  gleich, Umbauten und Löschen unter „Wartet auf Freigabe“, Ergebnis unter „Letzte Durchsicht“ in der Stand-Datei.
  Messbares prüft `gemeinsam/pruefen` immer: höchstens 800 Zeilen je Datei und 80 je Python-Funktion (Bestehendes in
  `laengen` der `fene-app.json`, darf nicht wachsen), keine Lücken HIGH/CRITICAL in ausgelieferten npm-Paketen.
- **Vor jedem Update sichern** (`stack.md` 8): `deploy` sichert vorher mindestens lokal, sonst Abbruch ohne Änderung.
- **Sprache:** Code und Datenbank englisch, Doku und Oberfläche deutsch (Hochdeutsch). Ansprache nach Textart, im
  Zweifel „du“:

  | Textart | Ansprache |
  |---|---|
  | App selbst (Oberfläche, Hilfe, Neuigkeiten), Mails an Personen, Startseiten | **du** |
  | Vorschläge an Organisationen, Impressum, Datenschutz, Verträge, Rechnungen | **Sie** |
  | Mails an Sammelpostfächer (z. B. Gemeindebüro) | ohne Anrede |
  | App-Administration (nur Betreiber) | **du**, Verträge und Rechnungen **Sie** |

  Feste Slogans und der App-Name dürfen bleiben, wie sie sind.
- **Commits** thematisch getrennt, deutsch. Committen ist erlaubt; vor Push oder Release sagen, was rausgeht –
  Claude Code fragt dafür beim Betreiber nach (Regel 11). Dringlichkeit ist kein Grund für ein eigenes Release.
  Aus einer Cloud-Sitzung (claude.ai/code) nur auf einen eigenen Branch, Zusammenführen als Pull Request macht der
  Betreiber.
- **Changelog:** `CHANGELOG.md`, das Neueste zuerst, `## [x.y.z] – JJJJ-MM-TT`, nach Bereichen gegliedert; jeder Punkt
  beginnt mit **Neu**, **Geändert** oder **Behoben**. In den Apps knapp und ohne Interna (keine Dienst-, Server- oder
  echten Kundennamen), in der App-Administration vollständig. Was Nutzer merken, zusätzlich in `NEUIGKEITEN.md`.
  Erlaubte Bereiche in `fene-app.json`; geprüft von `gemeinsam/pruefen` samt einer Version an allen Stellen.
  Fertige Änderungen bis zum Release ganz oben unter `## [Unveröffentlicht]` sammeln; beim Release in
  `## [x.y.z] – JJJJ-MM-TT` umbenennen (solange der Abschnitt oben steht, gibt es kein Release).
- **Kein Datum für Nutzer** (E18): Was Nutzer oder Besucher sehen (Versionshistorie, Neuigkeiten …), zeigt Versionen
  ohne Veröffentlichungsdatum, auch nicht als „vor 3 Tagen“, Tooltip oder im HTML. Nur die App-Administration zeigt
  Daten.
- **GitHub-Actions-Minuten sparen** (2.000 Minuten im Monat für alle Repos):
  - gesammelt pushen, vorher lokal prüfen (Tests, Lint, Typen, Oberfläche);
  - Versionssprung und Changelog im Release-Commit „Version x.y.z: …“; CI auf `main` überspringt ihn, der
    Release-Ablauf prüft ihn selbst;
  - CI auf `main` darf ganz entfallen, wenn sie Pull Requests prüft (`pull_request`): der Release-Ablauf prüft
    vollständig (Fassung 10 der gemeinsamen Teile, Vorschlag Pultnachbar); Lückenprüfung mit zwischengespeicherter
    grype-Datenbank (`luecken.sh`, Vorschlag Gschafft);
  - kein CI-Lauf für reine Doku (`paths-ignore`), `concurrency` mit `cancel-in-progress`, `timeout-minutes`, wenige
    Jobs, keine Zeitpläne; GitHub Actions nur auf festem Commit aus `gemeinsam/aktionen.json`. Geprüft von
    `gemeinsam/pruefen/test_ci.py`.
- **Release ohne Tag-Push** (E38): Das Release ist der Commit „Version x.y.z: …“ auf `main` (gepusht oder als Pull
  Request mit diesem Titel per „Squash and merge“). Der Release-Ablauf startet bei `push` auf `main` mit
  `paths: [CHANGELOG.md]`, nur für diesen Commit, und macht in dieser Reihenfolge: `gemeinsam/release/release.py
  version` (nichts zu tun, wenn es den Tag schon gibt oder „Unveröffentlicht“ oben steht), die CI-Prüfung
  (`uses: ./…ci.yml`), Bauen auf dem Arm-Runner, `gemeinsam/release/luecken.sh` je Image (vor dem Hochladen), Hochladen
  nach `ghcr.io/sirfene/<app>-*`, `gemeinsam/release/signieren.sh` (keyless, `id-token: write`), zuletzt
  `gemeinsam/release/tag-setzen.sh` (`contents: write`). **Tags nie von Hand.** Geprüft von `test_ci.py`.
- **Deploy** über „Update“ in der App-Administration (Ausführer, `<werkzeug> deploy <version>`), erst wenn der
  Release-Ablauf „success“ meldet. Nie auf dem Server bauen, kein Deploy ohne Version. Vor dem Umstellen prüft
  `deploy` die Signaturen (E39): `gemeinsam/release/signatur-pruefen.sh <repo> <image:version> …` – Exit 1 bricht ab
  ohne Änderung, Exit 3 (cosign fehlt auf dem Server) warnt; `faehigkeiten` meldet dann `signatur`. Notweg ohne
  Actions: `tools/images-notweg.sh` (`betreiber-vertrag.md`, Probe-Version ohne Signatur).
- **Sicherung** nach `sicherung.md`: nachts vollständig und verschlüsselt außer Haus, stündlich in der
  Hauptnutzungszeit, Zugang ohne Löschrecht, dauerhafter restic-Cache, jeder Lauf in den Kennzahlen.
- **Dateirechte:** Container, die auf den Server schreiben (Sicherung, Ablage, Uploads), laufen als Benutzer der App
  (`user: <uid>:<gid>`), nie als root, mit `umask 077`. Dateien mit Personendaten oder Geheimnissen 600, Ordner 700,
  das Home des App-Benutzers 750; der Deploy richtet Vorhandenes idempotent nach. Ordner mit
  `chmod u=rwx,go=,g-s` nachziehen, nicht mit `chmod 700`: GNU `chmod 700` lässt ein Set-Group-ID-Bit stehen
  (2775 → 2700; Hinweis Gschafft, Fassung 2.7). Prüfung bei jeder App und nach jedem
  Umzug: `find <home> -perm /o+r -type f` – Personendaten oder Geheimnisse dürfen nicht dabei sein. Dateien unter
  `/srv/eingang/sites/` mit 644 (Sticky-Bit: jede App ändert nur ihre eigenen). Die Gruppe `docker` macht jeden
  App-Benutzer faktisch zu root; die Trennung der Apps auf einem Server ist Ordnung, keine Sicherheitsgrenze (E22).
- **Container härten:** jeder Container mit `cap_drop: [ALL]` und `security_opt: ["no-new-privileges:true"]`, nur was
  nachweislich fehlt gezielt mit `cap_add` zurück (PostgreSQL: CHOWN, DAC_OVERRIDE, FOWNER, SETGID, SETUID). Images mit
  Datei-Capabilities vorher bereinigen (Caddy: `setcap -r`). Vor dem Ausrollen mit frischem **und** vorhandenem
  Datenordner testen.
- **Zustellprobleme** (E19): Jede App, die Mails verschickt, holt ihre nicht zustellbaren Adressen (Hard Bounce,
  Blockiert, Spam-Beschwerde) mindestens täglich **selbst** bei Brevo ab, mit eigenem Leseschlüssel je App und Server
  (Name und Frist mit Server, z. B. „Gschafft s1 – Zustellprobleme“; nicht in Keeper). Jede Mail trägt die
  Kennung `<app>-<kurzname>` (`X-Mailin-Tag`); Ereignisse ohne eigene Kennung werden beim Abholen verworfen, nie
  gespeichert oder geloggt. Jede Instanz sieht nur ihre eigenen. Nach außen nur die Kennzahl `mail_problems`
  (Ausführer-Schnittstelle). Brevo erlaubt dort nur wenige Abfragen je Minute (09.12.2026: 5): bei
  `x-sib-ratelimit-remaining: 0` bis `x-sib-ratelimit-reset` warten (höchstens 65 s), ein 429 nach dem Warten
  wiederholen, sonst gilt der Abruf als gescheitert.
- **Support-Mails** (E30, E32, E34): `kontakt@` und `billing@` jeder App landen im Postfach der App-Administration
  (Weiterleitung beim Domain-Anbieter an den Eingang). Die App betreibt kein eigenes Support-Postfach und holt keine
  Support-Mails ab; sie nennt die Adressen nur als Kontakt. Der **Datenschutzhinweis** der Startseite beschreibt
  diesen Weg: INWX leitet nur weiter (ohne Speicherung), Brevo (Sendinblue SAS, Paris) nimmt als Auftragsverarbeiter
  an, Ablage verschlüsselt bei der App-Administration auf Servern in Deutschland (Hetzner), keine Übermittlung
  außerhalb der EU; automatische Eingangsbestätigung mit Ticketnummer; Fristen: Anfragen 2 Jahre, `billing@` 6 Jahre,
  Anhänge 90 Tage nach Abschluss, Spam 30 Tage. Ändert sich der Weg, steht es in `gemeinsam/AUFGABEN.md`.
- **Demo:** Instanz `demo` (`art` = `demo`) unter `demo.<app-domain>` mit erfundenen Daten, `noindex`.
  - Anmeldung durch Antippen einer Rolle („Als <Rolle> ausprobieren“, alle Rollen der App einschließlich Admin der
    Organisation, nie Betreiber- oder Serverfunktionen), ohne Passwort, Code oder PIN; das normale Anmeldeformular
    bleibt klein erreichbar. Die Startseite führt mit „Demo ausprobieren“ direkt zur Rollenauswahl.
  - Immer sichtbare Leiste, die sagt, dass es eine Demo ist und nachts alles zurückgesetzt wird (Wortlaut frei, z. B.
    „Demo – alles wird nachts zurückgesetzt“). Zurücksetzen jede Nacht um 04:00 und per Knopf;
    es verweigert jede Datenbank, die nicht die Demo-Datenbank ist. Eine Demo-Sitzung endet spätestens dann.
  - In der Demo aus: Mails, Push, Passkeys, Sicherung, Verbindungen nach außen. Demo-Anmeldungen je IP begrenzt.
- **Rückmeldung beim Speichern:** Jede Aktion, die etwas ändert oder schickt, zeigt sofort, dass sie läuft, und lässt
  sich nicht doppelt auslösen (Knopf gesperrt). Ab etwa 0,2 Sekunden eine Ladeleiste oben und ausgegrauter,
  nicht klickbarer Inhalt bis zur Antwort samt Neuladen („Speichert …“ mit `role="status"`); am einfachsten zentral im
  API-Aufruf für alles außer GET. Hochladen und große Downloads mit Prozent. Kein Ausgrauen beim Lesen im Hintergrund.
- **Oberflächen-Prüfung:** `tools/ui-pruefung.py` mit Playwright auf Handy, Tablet bzw. Laptop und großem Bildschirm
  in Chromium und zusätzlich als **iPhone in WebKit** (Safari-Engine, `p.webkit`, Gerät „iPhone 13“ mit
  `device_scale_factor` 1, Fotos `iphone-…`), vor jedem Release mit Oberflächenänderung. Seiten länger als etwa
  20 000 px nur im sichtbaren Teil fotografieren (Bilder sind auf 32 767 px begrenzt). Großer Prüflauf aller Seiten spätestens nach jedem fünften solchen
  Release (Zähler `.git/<kürzel>-ui-deploys`). Nichts darf abgeschnitten sein, überstehen oder verschoben wirken.
  Jeder Browser-Container läuft mit `--ulimit core=0`: ein abstürzender Browser legt sonst Speicherabzüge von
  mehreren GB in den Repo-Ordner (Pultnachbar: 24 GB; geprüft von `gemeinsam/pruefen/test_browser.py`, Fassung 12).
  - **Gemeinsame Regeln** (E36): `gemeinsam/ui/ui-regeln.js`, nie in der App ändern. Aufruf über
    `gemeinsam/ui/fene_ui.py`: je Seite `fene_ui.regeln(page, optionen)` (Optionen im Kopf von `ui-regeln.js`: Handy,
    Touch, Karten, klickbare Elemente, Leisten oben, ausgenommene Bereiche), Fotos nur mit `fene_ui.foto(page, pfad,
    touch)` – Chromium verliert sonst nach jedem ganzseitigen Foto die Touch-Nachbildung. Touch-Läufe nur mit
    `has_touch=True` im Kontext. Eine Regel, die nicht passt, steht mit Grund unter `ohne` und wird gemeldet
    (Regel 10). Daneben eigene Regeln der App nur für ihre Besonderheiten.
  - **Neue Regel:** Findet der Nutzer einen neuen Darstellungsfehler, bekommt er eine Regel, nicht nur die Korrektur.
    Kann er jede App treffen, meldet die App ihn (Regel 10, mit Gegenprobe); die Regel kommt dann in
    `gemeinsam/ui/ui-regeln.js` samt Fall in `gemeinsam/ui/probe.py`, und alle Apps übernehmen die neue Fassung.
  - **Eingeklapptes mitprüfen:** Teile, die erst auf Knopfdruck erscheinen („+ … angeben“, „Mehr ▾“, `details`),
    öffnet die Prüfung und wendet die Regeln auch darauf an (Foto im Normalzustand, Regeln danach aufgeklappt).
  - Lange Wörter in schmalen Spalten umbrechen (`overflow-wrap: anywhere; hyphens: auto`), statt sie überstehen zu
    lassen (die Regel „beschriftung“ misst dafür die Textstücke selbst, nicht nur die Kästen).
  - **Statusleiste** (wie die App-Administration, am iPhone geprüft 10.12.2026): als App eine **undurchsichtige**
    Statusleiste – `apple-mobile-web-app-status-bar-style` weglassen oder `default`, nie `black-translucent` (iOS 26
    verwischt sonst auch unter der Leiste, CSS hilft nicht) – und `theme-color` im Ton des Seitenkopfs, je Farbschema
    (`media`) und bei eigenem Hell/Dunkel per Skript nachgezogen. Bei `viewport-fit=cover` beginnen oben anliegende
    Leisten unter `env(safe-area-inset-top)`; feste Leisten (`fixed`, `sticky`) brauchen den Abstand selbst. iOS liest
    den Stil nur beim Hinzufügen zum Home-Bildschirm: Wer die App vorher mit `black-translucent` installiert hatte,
    legt sie neu an. Geprüft von den Regeln `statusleiste` und `statusleiste-stil`.

## Statische Apps (E45)
Auch eine statische Seite ohne Server (Statusseite, Landingpage) ist eine App: eigenes Repo, `AGENTS.md` mit den
„Gemeinsamen Regeln“, `gemeinsam/` mit Abgleich, `fene-app.json`, Changelog mit Version, `docs/lizenzen.md`, CI nur
mit gemeinsam gepinnten Aktionen, UI-Prüfung mit `gemeinsam/ui`. Ausgeliefert über GitHub Pages (eigene Domain, HTTPS).
- `fene-app.json`: `"ci": {"pruefung": ".github/workflows/ci.yml", "release": null}`, `"werkzeug": null`,
  `"migrationen": null`; die Version steht in einer Datei `VERSION`.
- Die Prüfung braucht kein `workflow_call` und keine Release-Bedingung; `paths-ignore` für Daten, die Abläufe selbst
  schreiben.
- Entfällt: Backend, Datenbank, Alembic, Images und Signaturen, Ausführer und Werkzeug, Anmeldung, Sicherung.
- Kein Hinweis auf GitHub oder das Konto in der Seite; Schriften selbst ausgeliefert; im Repo keine Kunden- oder
  Instanznamen (Adressen nur als Repo-Geheimnis).
- Erscheinungsbild „Feneberg IT“ (Zeichen „fe“, Inter und Space Grotesk, gebrochenes Weiß, Grünschwarz, dunkles Grün).
<!-- gemeinsame-regeln:ende -->

## Aufbau
- `.upptimerc.yml`, `.github/workflows/uptime.yml`, `response-time.yml`, `summary.yml`: Upptime prüft und
  schreibt nach `history/` (Commits mit `[skip ci]`). Der Zeitplan „alle 5 Minuten“ startet bei GitHub nur
  unregelmäßig (13.12.2026: 3 Läufe in 2 Tagen); deshalb stößt die App-Administration die Prüfung alle 5 Minuten per
  `workflow_dispatch` an (ab 1.35.8; Token mit „Issues“ und „Actions: Lesen und Schreiben“; gelingt 30 Minuten lang
  kein Anstoß, meldet sie es unter „Zu tun“). Fällt der Anstoß dauerhaft aus, „alle 5 Minuten“ auf der Seite
  zurücknehmen. Die Seite nennt keine Zeit der letzten Prüfung (`lastUpdated` in `history/` ändert sich nur, wenn Upptime
  etwas schreibt: bei Änderung des Zustands und täglich mit den Antwortzeiten). Upptime-Seite und README von Upptime werden nicht genutzt.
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
- Oberfläche prüfen: `sh tools/ui-pruefung.sh` (nur Docker) vor jedem Commit, der `index.html`, `impressum.html`,
  `datenschutz.html`, `status.css` oder `status.js` ändert; erwartet „0 Befunde“. Prüft jede Seite als Handy,
  Laptop und großer Bildschirm (Chromium) und als iPhone (WebKit) mit den gemeinsamen Regeln aus `gemeinsam/ui`,
  dazu JS- und CSP-Fehler, in drei Lagen (ruhig, laufende Wartung, Ausfall; Beispieldaten im Skript). Fotos in
  `tools/shots/` (ignoriert) ansehen. Neue Fehlerart, die jede App treffen kann: Vorschlag an die App-Administration.
