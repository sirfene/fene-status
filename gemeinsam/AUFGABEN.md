# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

## Fassung 34 (15.12.2026, Docker-Netze, Release-Signatur auf s1 aktiv)
Anlass: Vorschlag Pultnachbar vom 14.12. („Docker-Netze: Vorrat reicht nicht, 172.31.0.0/16 trifft das
Hetzner-Gateway“), übernommen in `docs/stack.md` 12: feste Bereiche je App (`10.247` Gschafft, `10.248`
Pultnachbar, eine neue App bekommt den nächsten freien Bereich dort eingetragen), alles ohne feste Adresse aus
`default-address-pools` `10.250.0.0/16` (`server/neu/grundausstattung.sh` für neue Server); die Server-Prüfung 1.5.0
meldet Netze über dem Gateway und Server ohne eigenen Vorrat. Seit 15.12.2026 steht auf s1 `release_signers`: jedes
Update braucht die Signatur des Betreibers (`tools/freigeben.sh` in der App-Administration), Releases ab Fassung 33
haben dafür die Images im Tag.
- **Pultnachbar:** Vorschlag „Docker-Netze“ als übernommen in Fassung 34 eintragen und aus „Wartet auf Freigabe“
  nehmen. Sonst nichts – 2.84.0 nutzt `10.248` schon.
- **Gschafft:** nichts (nutzt `10.247` schon).
- **Statusseite:** nichts.

## Fassung 33 (14.12.2026, Images in der Signatur, Vertrag der Kennzahlen, Ladezeit, Kapazität)
Anlass: zweite Runde der Sicherheitsprüfung, alle Vorschläge vom Betreiber freigegeben (E54, E55). Neu: Grundregeln
3.3. `signieren.sh` sammelt die Digests, `tag-setzen.sh` schreibt sie in den Tag, der Betreiber signiert sie mit
(`tools/freigeben.sh`), der Ausführer 2.3.0 gibt sie dem Werkzeug als `FENE_RELEASE_IMAGES`, und
`signatur-pruefen.sh` lehnt andere Digests ab. `gemeinsam/kennzahlen.py` ist der Vertrag der Kennzahlen,
`gemeinsam/ui/ladezeit.js` misst die Ladezeit im Browser. Vorbild in der App-Administration:
`backend/src/fene_admin/services/ladezeit.py`, `api/v1/ladezeit.py`, `/api/v1/intern/ladezeit` und `deploy/fa`
(`ladezeit` in `kennzahlen`), `frontend/src/main.ts`.
- **Alle Apps mit Werkzeug (Pultnachbar, Gschafft):**
  - **Release-Ablauf:** `signieren.sh` und `tag-setzen.sh` laufen im selben Job (wie in der Vorlage) – dann steht im
    Tag „Images:“ mit allen signierten Images. Gegenprobe nach dem nächsten Release:
    `gh api repos/sirfene/<repo>/git/tags/$(gh api repos/sirfene/<repo>/git/ref/tags/v<x.y.z> -q .object.sha) -q .message`.
  - **Werkzeug:** `FENE_RELEASE_IMAGES` muss bis zu `signatur-pruefen.sh` durchkommen (kein `env -i`, kein `sudo`
    ohne `--preserve-env=FENE_RELEASE_IMAGES`). Gegenprobe lokal: mit einer falschen Liste bricht `deploy` vor jeder
    Änderung ab, ohne die Variable läuft es wie bisher.
  - **Kennzahlen-Vertrag:** ein Test, der die echte Ausgabe von `kennzahlen` (mit gefüllten Blöcken: Sicherung, Köder,
    Leistung, Ladezeit) mit `gemeinsam/kennzahlen.py` prüft (`pruefen(out) == []`); Pfad als `"kennzahlen_test"` in
    `fene-app.json` (prüft `test_kennzahlen.py`).
  - **Ladezeit:** `gemeinsam/ui/ladezeit.js` nach dem Anmelden einmal aufrufen (mit den Köpfen, die eure API für
    schreibende Anfragen verlangt), Endpunkt nur mit Sitzung, Werte gekappt, gleitend 60 Minuten im Prozess,
    Kennzahl `ladezeit` wie in `docs/ausfuehrer-schnittstelle.md`. Keine Adresse, kein Pfad, kein Konto speichern.
  - **Kapazitätsprobe:** lokal auf der Server-Nachbildung 20 Instanzen anlegen (Demo-Daten), Leerlauf 300 s mit
    `gemeinsam/db/leerlauf.py`, dann RAM je Instanz und gemeinsam (Datenbank, Caddy) in die Stand-Datei unter
    „Zuletzt erledigt“. Was ab 20 Instanzen kippt (Netze, Ports, Datenbankverbindungen, Speicher), selbst beheben
    oder unter „Wartet auf Freigabe“.
- **Statusseite:** nur die Regeln (kein Werkzeug, keine Kennzahlen).

## Fassung 32 (14.12.2026, UI-Zähler ohne Tags)
Anlass: Vorschlag der Statusseite vom 14.12. („UI-Zähler für Apps ohne Release-Tags“): statische Apps haben keine Tags,
der Zähler schwiege dort immer. Neu: Grundregeln 3.2, Abschnitt „Statische Apps“: ohne Release-Tags entfällt der
Zähler, solange jede UI-Prüfung alle Seiten prüft.
- **Statusseite:** kein `tools/ui-review-stand`, kein `ui_pfade` (Aufgabe aus Fassung 31 entfällt); den Hook aus dem
  Pflichtteil trotzdem eintragen (`test_claude`), er schweigt ohne Stand. Vorschlag als übernommen eintragen.
- **Andere Apps:** nur die Regeln.

## Fassung 31 (14.12.2026, UI-Zähler aus den Tags)
Anlass: Der Zähler fürs große UI-Review (`.git/<kürzel>-ui-deploys`) musste nach jedem Deploy von Hand auf dem Mac
weitergezählt werden, ging in Cloud-Sitzungen und anderen Klonen verloren und wurde vergessen. Neu: Grundregeln 3.1,
`gemeinsam/ui/ui_zaehler.py` rechnet aus den Tags des Release-Ablaufs, wie viele Releases seit dem letzten großen
Review die Oberfläche geändert haben, und erinnert ab fünf beim Sitzungsstart (zweiter SessionStart-Hook im
Pflichtteil `gemeinsam/claude-settings.json`, geprüft von `test_claude.py`). Die App-Administration nutzt ihn schon.
- **Alle Apps:**
  - Den zweiten SessionStart-Hook aus `gemeinsam/claude-settings.json` wörtlich in `.claude/settings.json` übernehmen.
  - `tools/ui-review-stand` anlegen: eine Zeile mit dem Tag des Releases, bei dem das letzte große UI-Review war
    (aus dem alten Zähler zurückrechnen: `python3 gemeinsam/ui/ui_zaehler.py --zeigen` mit verschiedenen Ständen, bis
    die Zahl zum alten Zähler passt). Ohne die Datei schweigt der Zähler.
  - Liegt die Oberfläche nicht unter `frontend/`: `"ui_pfade": [...]` in `fene-app.json` (Ordner mit `/` am Ende).
  - Den alten Zähler entfernen: Datei unter `.git/`, Aufruf im Deploy, eigene Regeln dazu in `AGENTS.md`.
    Gegenprobe: `python3 gemeinsam/ui/ui_zaehler.py --zeigen` nennt die erwarteten Releases.
- **Statusseite:** `"ui_pfade": ["index.html", "status.css", "status.js", "fonts/"]` (oder was die Oberfläche
  ausmacht). Zum Vorschlag vom 14.12. („`VERSION` gegen den Changelog prüfen“): ist schon erfüllt – `VERSION` steht
  bei dir unter `versionen`, `test_versionen` vergleicht sie mit der obersten Version im Changelog. Gegenprobe der
  App-Administration mit einer Kopie: `VERSION` 0.0.1 → „AssertionError: '0.3.6' != '0.0.1'“, zurück → OK. Den
  Vorschlag als erledigt eintragen und die eigene Regel in `AGENTS.md` streichen; Grundregeln 3.1 sagen es jetzt
  im Abschnitt „Statische Apps“.

## Fassung 30 (14.12.2026, Regel-Diät, Release-Signatur)
Anlass: Entscheidungen des Betreibers zur Sicherheitsprüfung vom 14.12. Die Gemeinsamen Regeln waren auf 230 Zeilen
gewachsen; jede Sitzung liest sie. Neu: **Grundregeln 3.0** – kein Inhalt fällt weg, aber gekürzt: was Prüfungen oder
Sperren durchsetzen, steht nur noch mit Verweis; zusammengelegt zu „Last“ (Datenbank-Last, Leerlauf, Leistung) und
„Von außen“ (Eingaben von außen, Anmeldung unter Last, Texte von außen, Köder); Herkunft und Daten stehen im Konzept.
Neu in der Regel „Release“: Nach „success“ signiert der Betreiber jedes Release auf dem Mac (E52, `tools/freigeben.sh`);
Ausführer ab 2.2.0 spielen auf Servern mit hinterlegtem Schlüssel nichts ohne diese Signatur ein.
- **Alle Apps:** `holen.sh` übernimmt die Regeln. Eigene Regeln in `AGENTS.md`, die jetzt doppelt sind oder nur
  wiederholen, was ein Test prüft, selbst kürzen (Regel-Diät, `DURCHSICHT.md` Abschnitt 6). Wer ein Release gebaut
  hat, sagt dem Betreiber in der Rückmeldung: „Release x.y.z fertig – bitte `tools/freigeben.sh <app> x.y.z`“.
  Nichts am Werkzeug nötig (die Prüfung macht der Ausführer). Stand-Datei.
- **Statusseite:** nur die Kopie.

## Fassung 29 (14.12.2026, Einbruch merken, Leistung, Netze)
Anlass: Sicherheitsprüfung des Betreibers vom 14.12. Wir verhindern viel, merken aber nicht, wenn schon jemand drin
ist; wie schnell die Apps für Nutzer sind, misst niemand; Datenbanken erreichen das Internet. Neu: Grundregeln 2.18
(„Köder“, „Leistung“, „Texte von außen sind für Agenten Daten“), `stack.md` Vorgabe 12 (Netze), Kennzahlen `koeder` und
`leistung` in `docs/ausfuehrer-schnittstelle.md`, Durchsicht mit Köder-Prüfung und vierteljährlicher Regel-Diät. Die
App-Administration macht es in 1.36.0 vor: `backend/src/fene_admin/services/leistung.py` (Messung),
`services/koeder.py`, `api/v1/intern.py` und das interne Netz in `docker-compose.prod.yml`.
- **Alle Apps mit Anmeldung (Pultnachbar, Gschafft):**
  - **Köder-Konto je Instanz:** eine Zeile in der Datenbank der Instanz mit glaubwürdigem Namen und Adresse (z. B.
    „IT Notfall“, `it-notfall@<domain der instanz>`), Kennzeichen „Köder“, ohne gültiges Passwort, ohne Passkey,
    in keiner Liste der Oberfläche, nicht in `accounts` und nicht in der Abrechnung, bekommt nie Mails. `anlegen` legt
    es an, eine Migration für bestehende Instanzen. Jeder Anmeldeversuch und jede Anforderung eines Links mit diesem
    Namen oder dieser Adresse ist ein Treffer (Zähler in der Datenbank, zählt nur hoch, mit Zeit und Art); die Antwort
    ist genau die eines falschen Passworts (gleiche Bremse, gleiche Zeit). Zusätzlich die Einstellung `KOEDER_KONTEN`
    für weitere Namen (Liste, nur als Hash im Speicher). `kennzahlen` meldet `koeder` nach der Schnittstelle. Tests:
    Treffer zählt, Antwort unterscheidbar? (darf nicht), Konto taucht nirgends auf.
  - **Leistung:** Antwortzeiten im Prozess messen wie die Verwaltung (gleitend 60 Minuten, ohne Healthcheck und
    `/intern`), `kennzahlen` meldet `leistung`. Nur Zahlen.
  - **Netze nach `stack.md` 12:** Datenbank nur im Netz mit `internal: true`, API und Worker zusätzlich im normalen
    Netz, wenn sie nach draußen müssen. Mit frischem und vorhandenem Datenordner testen.
  - Changelog-Eintrag im passenden Bereich deiner `fene-app.json`, Stand-Datei.
- **Gschafft:** Alle Instanzen und der gemeinsame Datenbankserver hängen in einem Netz (`gschafft_default` aus
  `deploy/kern.yml`): Die API eines Kunden erreicht die API jeder anderen Instanz und den Datenbankserver direkt, nur die
  Zugangsdaten trennen. Pultnachbar trennt je Instanz (`pn-<k>`). Nichts umbauen: in der Stand-Datei unter „Wartet auf
  Freigabe“ beschreiben, was eine Trennung je Instanz kosten würde (Netze, RAM, Ablauf von `anlegen` und
  `stilllegen`) – der Betreiber entscheidet (E50).
- **Pultnachbar:** prüfen und in der Stand-Datei vermerken, ob der gemeinsame Datenbankserver in den Netzen `pn-<k>`
  aller Instanzen hängt und ob er Verbindungen nur zur eigenen Datenbank jeder Instanz erlaubt (`pg_hba.conf`).
- **Statusseite:** nichts außer der Kopie (statisch, keine Anmeldung, keine API).

## Fassung 28 (13.12.2026, Leerlauf)
Anlass: Lastprüfung des Betreibers vom 13.12. Jede Instanz läuft rund um die Uhr, ein Server hat 2 Kerne für alle
Apps; was im Leerlauf jede Minute läuft, kostet mit jeder Instanz mehr. Neu: Grundregel „Leerlauf“ (Grundregeln
2.17), `stack.md` Vorgabe 11 und `db/leerlauf.py` (Beschreibung in `LIESMICH.md`).
- **Alle Apps:** gegen die lokal laufende Demo `python3 gemeinsam/db/leerlauf.py --container '<Muster der
  Container>' --db '<psql-Befehl>' --werkzeug <dein Werkzeug> --sekunden 300` (Beispiele im Kopf der Datei). Erst
  vor den Änderungen messen, dann danach, beide Ergebnisse (Werte je Minute) in die Stand-Datei. Ziel „0 Befunde“;
  was sich nicht erreichen lässt, mit Grund unter „Wartet auf Freigabe“. Healthcheck der API nach `stack.md` 11.
  Changelog-Eintrag im passenden Bereich deiner `fene-app.json`.
- **Gschafft** (lokal gemessen gegen die laufenden Instanzen, 13.12.):
  - `deploy/gs liste` startet je Instanz jede Minute `docker exec … python -m gschafft.cli version` – rund 0,4 s CPU
    je Instanz und Minute, mehr als die API selbst im Leerlauf. Version aus dem Image-Tag, Zustand aus einem
    `docker ps`/`docker inspect` für alle Instanzen; nichts im Container starten.
  - `kennzahlen` startet je Instanz `python -m gschafft.cli kennzahlen` (rund 0,5 s CPU, alle 5 Minuten): über den
    internen Kennzahlen-Endpunkt der laufenden API holen.
  - Healthcheck in `deploy/instanz.yml` alle 15 s mit `urllib` (rund 0,1 s CPU je Prüfung): jede Minute und schlank.
  - Leerlauf der API mit nachgebildetem Ausführer-Takt 2,4–2,6 % eines Kerns, ohne 1,2 %. Nach den Änderungen
    erneut messen.
- **Pultnachbar** (aus dem Code gelesen, nicht gemessen – bitte mit `leerlauf.py` bestätigen):
  - `deploy/pn liste` fragt je Instanz `docker compose exec -T web wget …/health` (laufende Version) und zweimal
    `docker inspect`: Version aus dem Image-Tag, alles aus einem `docker ps`/`docker inspect`; kein `exec`.
  - `kennzahlen` über `docker compose exec web wget …`: mindestens `docker exec` statt Compose (Compose liest bei
    jedem Aufruf alle Dateien neu), besser ohne Programmstart im Container, falls der Endpunkt anders erreichbar ist.
  - Healthcheck in `deploy/instanz.yml` alle 30 s mit `urllib`: jede Minute und schlank.
  - `pn versionen` (vom Ausführer alle 5 Minuten, 10 Minuten zwischengespeichert) startet jedes Mal einen neuen
    API-Container (`docker run … python -m pultnachbar.cli registry-versionen`) – Container anlegen und die App
    laden, nur für eine Liste aus der Registry. Wie Gschafft (`deploy/versionen.py`, Python auf dem Server, nur
    Standardbibliothek) ohne Container holen.
  - Worker: `schedule_periodic` läuft bei jedem Durchlauf (alle 5 s, zwei Abfragen) – nach der Uhr höchstens jede
    Minute. Die Tabelle der Hintergrundaufträge wird nie geleert (der SharePoint-Abgleich allein legt 288 Zeilen am
    Tag je Instanz an): erledigte und endgültig gescheiterte Aufträge im täglichen Aufräumen (`purge_old`) nach
    einer Frist löschen (z. B. 30 Tage). Prüfen und in der Stand-Datei begründen, ob der SharePoint-Abgleich nachts
    seltener laufen kann.
  - `frontend/src/App.vue`: `refreshReviewCount` jede Minute auch bei verdeckter Seite – nur bei sichtbarer Seite
    wie die anderen Ansichten (`document.visibilityState`), beim Sichtbarwerden einmal sofort.
  - Vorschlag „UI-Regel suchfeld“ vom 13.12. übernommen: Die Regel zieht jetzt die Innenabstände aller Vorfahren
    zwischen Feld und Bereich ab (Gegenprobe in `ui/probe.py` mit deinem Dialog: 100 % kein Befund, 80 % Befund).
    Die Übergangslösung `suchbereich: ".toolbar, .card, .dlg, main"` entfernen, UI-Prüfung bis „0 Befunde“,
    Vorschlag auf „Stand: übernommen in Fassung 28“ setzen.
- **Statusseite:** nichts außer der Kopie (statisch, kein Leerlauf). Dein Vorschlag vom 13.12. (Anstoß der Prüfung
  per `workflow_dispatch`) ist mit Verwaltung 1.35.8 übernommen; du hast ihn schon geschlossen.
- Bereits in Ordnung, nichts tun: „zuletzt aktiv“ der Sitzungen wird in beiden Apps gedrosselt geschrieben; der
  Gschafft-Worker läuft jede Minute; die Oberfläche von Gschafft gleicht nur bei offenen Einträgen ab.

## Fassung 27 (13.12.2026, Angriffsproben nach den ersten Läufen)
- Nach dem Vorschlag von Gschafft vom 13.12.: `roh` (Datei als Rumpf), `werte` (Platzhalter nach der Anmeldung
  gelesen), `oeffnet: false` (Ablage, die Dateien nie öffnet), `gross` mit nur einem Host-Kopf, `raten` je Konto
  auch dann geprüft, wenn die Grenze je Konto die engere ist, XLSX-Bombe unter 1 MB gepackt, Gegenprobe mit einer
  harmlosen Datei vor den Bild- und PDF-Bomben. Beschreibung in `LIESMICH.md`.
- **Gschafft:** `tools/proben.py` löschen; in `fene-app.json` unter `proben` die Platzhalter über `werte` angeben
  (`beschaeftigter`, `monat`, `freier_tag`) und bei den Belegen `"oeffnet": false`. Gegenprobe: `python3
  gemeinsam/proben/proben.py` zeigt „0 Befunde“ (gegen die lokale Demo hinter dem Caddy von der App-Administration
  so gelaufen: Profilbild 422, Import 422, Belege gespeichert, nicht geöffnet, Formel nur als Text, `gross` 413).
  Den offenen Punkt „PDF-Belege“ in der Stand-Datei streichen: Der Betreiber hat entschieden, es so zu lassen (keine
  neue Abhängigkeit, Belege werden nie geöffnet).
- **Pultnachbar:** Angaben prüfen; Stellen, die Dateien nur ablegen, bekommen `"oeffnet": false`, Dateien ohne
  Formular `"roh": true`.
- **Statusseite:** nichts außer der Kopie.
- Changelog-Eintrag im passenden Bereich deiner `fene-app.json`.

## Fassung 26 (13.12.2026, Angriffsproben mit Sitzung)
- `proben/proben.py` mit den Proben `bomben`, `formel`, `fuellen` (Dateien aus `proben/bomben.py`), dazu die Angaben
  `kopf`, `sitzung`, `hochladen`, `fuellen`, `formel` (Beispiel und Bedeutung in `LIESMICH.md`). Sie wiederholen die
  Proben vom 12.12. (Fassungen 17 und 18) und sollen „0 Befunde“ zeigen.
- **Gschafft:** als Demo-Besucher: Profilbild (`bild`), Import (`xlsx`), Belege (`pdf`, dazu `fuellen` mit der
  Grenze der Demo), Stundenzettel-Export mit Formel in der Notiz (`formel`). Läuft die Demo lokal hinter dem Caddy,
  `api` auf diesen Caddy und `kopf` mit dem Namen der Demo.
- **Pultnachbar:** jede Stelle, die Bilder oder PDFs öffnet (Profilbild, Noten/`pdf_check`), Ablage füllen mit der
  Grenze der Demo, jeder Export mit Text von Mitgliedern als `formel`.
- **Statusseite:** nichts außer der Kopie.
- Was sich nicht über die Angaben prüfen lässt (z. B. Demo-Konten nicht sperrbar), bleibt in den eigenen Tests der
  App. Befunde beheben oder unter „Wartet auf Freigabe“ in die Stand-Datei; Changelog-Eintrag im passenden Bereich
  deiner `fene-app.json`.

## Fassung 25 (13.12.2026, Angriffsproben)
- Neu `proben/proben.py`: Angriffsproben gegen die lokal laufende App – `offen` (jeder Endpunkt der OpenAPI ohne
  Anmeldung), `csrf` (ohne Schutzkopf 403, fremde Herkunft nicht freigegeben), `raten` (Bremse je Adresse und je
  Konto), `last` (40 gleichzeitige Anmeldungen ohne 5xx und Neustart), `gross` (413 über Caddy), `koepfe`
  (Sicherheitsköpfe). Nur Standardbibliothek, nur gegen Loopback und private Netze. Teil der Durchsicht.
- Neu `pruefen/test_vhtml.py`: jedes `v-html` mit Begründung `<!-- eslint-disable-next-line vue/no-v-html -- Grund -->`
  höchstens fünf Zeilen davor.
- **Alle Apps mit API:** `proben` in `fene-app.json` eintragen (Beispiel in `LIESMICH.md`), die Proben lokal bis
  „0 Befunde“ laufen lassen, Befunde beheben oder unter „Wartet auf Freigabe“ in die Stand-Datei. Die
  Entwicklungs-API übernimmt `X-Forwarded-For` wie in Produktion (`--proxy-headers --forwarded-allow-ips=*`), sonst
  überspringt die Probe die Bremse je Konto und die Last. Für `gross` und `koepfe` das Web-Image lokal starten und
  `caddy` angeben; geht das nicht ohne Umbau, Grund in die Stand-Datei.
- **Gschafft:** `frontend/src/components/SheetPreview.vue` – Begründung vor `v-html` (Texte aus `sheetPreview.ts`,
  Namen maskiert).
- **Pultnachbar:** `frontend/src/components/Icon.vue` – Begründung vor `v-html` (feste SVG-Pfade aus `PATHS`).
- **Statusseite:** nichts außer der Kopie (keine API, kein `.vue`).
- Changelog-Eintrag im passenden Bereich deiner `fene-app.json`.

## Fassung 24 (13.12.2026, GitHub Actions auf Node 24, Ergebnisse der ersten Durchsicht)
- `aktionen.json`: `actions/checkout` v7.0.1 und `actions/setup-node` v7.2.0 (beide Node 24; die bisherigen v4.4.0
  laufen auf Node 20, das GitHub abschaltet – Warnung in den Läufen). `release/vorlage-release.yml` nachgezogen.
- **Alle Apps:** in `.github/workflows/*.yml` die beiden Zeilen auf den neuen Commit setzen (die Prüfung `test_ci`
  meldet sie). Bei `setup-node` mit `cache: npm` ändert sich nichts; ohne `packageManager` in der `package.json`
  cacht v7 nicht von selbst.
- `DURCHSICHT.md` nach der ersten Durchsicht (Vorschlag Gschafft): ruff `S` und `B` fest in der Auswahl statt
  einmaligem Lauf, Actions-Minuten aus den Läufen des Repos statt über die Abrechnung.
- **Alle Apps mit Python:** `S` und `B` in `[tool.ruff.lint] select`, für Tests `S101`, `S105`–`S108` ausnehmen,
  Befunde beheben oder mit `# noqa: S… – Grund` ausnehmen (Gschafft hat es schon).
- Die Verwaltung zeigt den Befund „Hochladen“ unter 1 GB in MB (Vorschlag Gschafft) – für die Apps nichts zu tun.
- Ein Release nur, wenn ohnehin etwas Ausgeliefertes ansteht (Grundregel 12).

## Fassung 23 (13.12.2026, Korrektur zu 22)
- `pruefen/test_laengen.py` übersprang unter Python vor 3.12 (macOS) still alle Funktionen von Dateien mit neuerer
  Syntax; jetzt überspringt sie dort den ganzen Test sichtbar, ab 3.12 sind unlesbare Dateien ein Fehler. Die Zahlen
  in Fassung 22 sind mit Python 3.15 nachgemessen. Wer `laengen` mit dem macOS-Python gefüllt hat: in der CI oder
  im Container nachprüfen und fehlende Funktionen ergänzen. Sonst nichts zu tun.

## Fassung 22 (13.12.2026, Durchsicht)
Freigabe Betreiber 12.12. („Aufräumen und Durchsicht“ als feste Liste).
- Grundregeln 2.16 (übernimmt `holen.sh`): neue Konvention „Durchsicht“; Regel 12: Fassungen ohne Ausgeliefertes
  brauchen kein eigenes Release (Push gesammelt); „Eingaben von außen“ nennt die Kennzahl `uploads`.
- Neue Prüfungen `pruefen/test_laengen.py` und `pruefen/test_npm_audit.py`. `test_laengen` schlägt fehl, bis die
  heutigen Überlängen in `fene-app.json` stehen: `"laengen": {"<datei>": zeilen, "<datei>::<funktion>": zeilen}` mit
  den Zahlen, die die Prüfung meldet (Stand der App-Administration am 13.12.: Gschafft 4 Funktionen, Pultnachbar
  3 Dateien und 17 Funktionen). Die Prüfung mit Python ab 3.12 laufen lassen (CI, Container); ältere
  Python-Versionen lesen neuere Syntax nicht und überspringen sie. Nichts aufteilen, nur eintragen; Aufteilen gehört in die Durchsicht. `test_npm_audit`
  lief am 13.12. für beide Apps ohne Befund.
- Stand-Datei: neuer Abschnitt „## Letzte Durchsicht“ (Vorlage in `gemeinsam/LIESMICH.md`).
- **Alle Apps:** die erste Durchsicht nach `gemeinsam/DURCHSICHT.md` gleich mit dieser Fassung (statt Anfang
  Januar), Ergebnis in die Stand-Datei.
- Kein eigenes Release nötig (nur Prüfungen und Doku), außer die Durchsicht ändert Ausgeliefertes.

## Fassung 21 (13.12.2026, Kennzahl fürs Hochladen)
Aus dem Vorschlag von Pultnachbar vom 13.12. („Kennzahl für die Obergrenze fürs Hochladen“): übernommen.
- Schnittstelle (`docs/ausfuehrer-schnittstelle.md` der App-Administration, `kennzahlen`): neues Feld
  `"uploads": {"used_mb": …, "limit_mb": …, "percent": …}` – Summe aller Ablagen, die von außen gefüllt werden, und
  ihre Obergrenze (Fassung 18: Demo 50, Kundeninstanz 5 120 MB). Die Verwaltung meldet ab 80 % einen Befund (Bereich
  „Hochladen“, nicht für Demos) in „Zu tun“ und der Mail an den Betreiber.
- **Gschafft:** `uploads` in `kennzahlen` melden (Belege, Profilbilder, Importe wie bei der Obergrenze aus Fassung 18).
  Gegenprobe: `kennzahlen <kurzname>` zeigt das Feld; mit `limit_mb` künstlich klein erscheint in der Verwaltung
  (lokal) der Befund.
- **Pultnachbar:** Feld bleibt wie gemeldet. Die Warnmail bei 80/90 % nur noch an die Admins der Instanz, nicht mehr
  an den Betreiber (der bekommt den Befund aus der Verwaltung, sonst doppelt). Vorschlag in
  `docs/vorschlaege-app-administration.md` auf „übernommen in Fassung 21“ setzen.
- **Statusseite:** nichts zu tun.

## Fassung 20 (13.12.2026, Ordner auf dem Mac)
Der Betreiber hat die Repos auf dem Mac umgezogen: alle unter `~/fene-apps/` (`app-admin`, `gschafft`, `pultnachbar`,
`status`, `soienscore`), Workspace-Dateien für VS Code zentral in `~/fene-apps/workspaces/`. Übergangsweise zeigt
`~/fene-app-admin` noch auf den neuen Ort; der verschwindet, sobald alle Apps Fassung 20 haben.
- Grundregeln 2.15 (übernimmt `holen.sh`): Pflichtlektüre unter `~/fene-apps/app-admin/docs/`.
- `holen.sh` sucht die Quelle jetzt unter `~/fene-apps/app-admin` (alter Ort nur noch als Rückfall).
- **Alle Apps:** In den eigenen Zeilen der `AGENTS.md` (außerhalb der „Gemeinsamen Regeln“, z. B. „Pflichtlektüre“)
  `~/fene-app-admin` durch `~/fene-apps/app-admin` ersetzen; ebenso in eigener Doku, wo der Mac gemeint ist (nicht
  die Ordner der Apps auf den Servern, z. B. `~/pultnachbar` beim Deploy). Keine `*.code-workspace` mehr im Repo;
  falls eine eingecheckt ist, löschen und `*.code-workspace` in `.gitignore`.

## Fassung 19 (13.12.2026, Sicherheit)
Aus der Server-Prüfung 1.4.0 vom 13.12. (Trivy auf s1).
- Grundregeln: `stack.md` „Web-Image“ nennt die gepinnten Bibliotheken (keine neue Fassung der Grundregeln nötig,
  `holen.sh` übernimmt die Datei nicht; hier zur Kenntnis).
- **Alle Apps mit Web-Image (Gschafft, Pultnachbar):** Caddy im offiziellen Image 2.11.9 hat `klauspost/compress`
  v1.20.1 (CVE-2026-116591, HIGH; Trivy meldet sie in `gschafft-web:0.33.2` und `pultnachbar-web:2.80.0`). In
  `frontend/Dockerfile` die xcaddy-Zeile erweitern und `x/net` mitziehen:
  `RUN xcaddy build --replace golang.org/x/net=golang.org/x/net@v0.64.0 --replace github.com/klauspost/compress=github.com/klauspost/compress@v1.20.5`
  (in der App-Administration lokal gebaut und mit Trivy geprüft: danach 0 Lücken HIGH/CRITICAL mit Korrektur).
  Mit dem nächsten Release ausliefern.
- **Pultnachbar:** Die Server-Prüfung meldet in `pn_schwabsoien` den Fremdschlüssel `audit_log(actor_id)` ohne Index
  (2 022 Zeilen) – Index-Migration. Die Meldung „Tabelle job … ganz gelesen“ zählt seit Start der Datenbank, also
  noch vor Migration 0044; sie verschwindet, sobald die Prüfung die Wochendifferenz hat (nächster Montag). Nichts tun.

## Fassung 18 (12.12.2026, Sicherheit)
Dritte Runde der Angriffsproben (Lastangriffe, `docs/angriffe.md` der App-Administration). Dringend wie Fassung 17,
zusammen mit ihr als ein Release möglich. Entschieden vom Betreiber (12.12.2026): ein Passwortvergleich zur Zeit
(nicht Argon2 schwächer machen); Obergrenze fürs Hochladen in der Demo 50 MB je Instanz, darüber 429, bei
Kundeninstanzen 5 GB mit Warnung ab 80 % (über die Kennzahlen, wie die Speicherwarnungen).
- Grundregeln 2.14 (übernimmt `holen.sh`): neue Konvention „Anmeldung unter Last“, Obergrenze fürs Hochladen; Regel 12 ohne festen Takt (mehrere Fassungen am Tag möglich).
- **Gschafft:**
  - Anmeldung: Die Bremse gilt nur je E-Mail-Adresse (`"pw:" + email`), nicht je IP-Adresse; Argon2 läuft auch für
    unbekannte Adressen (64 MB). **8 gleichzeitige Anmeldungen mit zufälligen Adressen** brachten die API der Instanz
    über ihre Speichergrenze (OOM, Neustart, 502) – ohne Anmeldung, für jede Instanz. Gleichzeitige Vergleiche
    begrenzen (Vorbild App-Administration `auth/passwords.py`: ein Platz, 5 s warten, sonst 429), Bremse zusätzlich
    je IP-Adresse, vor dem Vergleich geprüft. Gilt ebenso für die Geräte-PIN (`verify_secret`, auch Argon2).
  - Belege: Ein Demo-Besucher lud 20 × 15 MB in einer Sekunde hoch, alles angenommen (Ablage der Demo danach
    300 MB). Ohne Obergrenze füllt er in Minuten die Platte, auf der alle Instanzen und Datenbanken liegen.
    Obergrenze je Instanz als Summe aller Ablagen (Belege, Profilbilder, Importe): Demo 50 MB, darüber 429 mit
    klarer Meldung; Kundeninstanz 5 GB, Warnung ab 80 %.
- **Pultnachbar:**
  - Anmeldung: dasselbe Muster (Argon2 64 MB, API 500 MB, Fehlversuche werden erst nach dem Vergleich gezählt; viele
    gleichzeitige Versuche kommen alle durch die Bremse). Nicht live geprüft – gleichzeitige Vergleiche begrenzen
    wie oben, dann selbst mit 40 gleichzeitigen falschen Anmeldungen probieren (Speicher der API beobachten).
  - Hochladen (Scans, Rückmeldungen, Bilder): Summe je Instanz begrenzen wie bei Gschafft – Demo 50 MB, darüber
    429; Kundeninstanz 5 GB, Warnung ab 80 % (vorhandene Speicherwarnungen bei 80/90 % darauf beziehen). Die
    Grenze je Kunde lässt sich später heben.

## Fassung 17 (12.12.2026, Sicherheit)
Aus den lokalen Angriffsproben vom 12.12. (`docs/angriffe.md` der App-Administration). Dringend, weil die öffentliche
Demo betroffen ist: zuerst erledigen, als eigenes Release.
- Grundregeln 2.12 (übernimmt `holen.sh`): neue Konvention „Eingaben von außen“.
- Neue Prüfung `pruefen/test_caddy.py`: Caddy-Dateien, die an die API weiterreichen, begrenzen die Größe von
  Anfragen. Grenze nach der größten echten Anfrage setzen (Pultnachbar hat 120 MB für Scans; das bleibt).
- **Gschafft:**
  - Profilbild: ein PNG von 168 KB mit 7 700 × 7 700 Pixeln brachte die API der Demo dreimal hintereinander über
    ihre Speichergrenze (Neustart, 502). Jede angemeldete Person kann das, in der Demo jeder Besucher. Pixelzahl vor
    dem Dekodieren begrenzen (z. B. 25 Mio.), JPEG mit `draft` laden.
  - Import von Beschäftigten: eine XLSX von 1,5 MB, die zu 1,5 GB entpackt (`sharedStrings.xml`), brachte die API
    ebenso zum Absturz (in der Demo jeder Besucher als Gemeindebüro). Entpackte Größe der ZIP-Einträge vor
    `load_workbook` prüfen (z. B. höchstens 20 MB).
  - Stundenzettel: eine Notiz, die mit `=` beginnt (`=HYPERLINK("https://…"&B1, …)`), steht im XLSX als Formel.
    Beschäftigte können so Formeln in die Datei des Gemeindebüros und der VG schmuggeln. Text in `sheets.py` immer
    als Text schreiben (Datentyp `s` oder `'` davor).
  - Demo: Besucher können als Gemeindebüro die Konten der Demo sperren; die Rolle ist dann bis zum nächtlichen
    Zurücksetzen nicht nutzbar (Meldung „Demo wird gerade neu angelegt“). Sperren und Ändern der Demo-Konten in der
    Demo abweisen.
  - `frontend/Caddyfile`: Grenze für Anfragen (die neue Prüfung meldet sie).
- **Pultnachbar:**
  - Profilbild: ein PNG von 251 KB mit 9 400 × 9 400 Pixeln braucht beim Verkleinern 748 MB, die API hat in
    Produktion 500 MB. Pixelzahl vor dem Dekodieren begrenzen; dieselbe Grenze für Bilder in Rückmeldungen und
    Handy-Scans prüfen (Worker 600 MB).
  - Geprüft ohne Befund: PDF mit einer Million Seiten, PDF mit einem Strom, der auf 1 GB entpackt, Seitenbaum als
    Schleife – alle abgewiesen, API unberührt (`pdf_check.py`). Ohne Anmeldung antworten nur `health` und `branding`.

## Fassung 16 (12.12.2026)
- Grundregeln 2.11 (übernimmt `holen.sh`): Die wöchentliche Server-Prüfung misst die Datenbank-Last auf dem Server
  (Bereich „Datenbank“, ab Server-Prüfung 1.3.0). Nichts zu tun; Befunde von dort wie eigene beheben.

## Fassung 15 (12.12.2026)
- Grundregeln 2.10 (übernimmt `holen.sh`): Regel 12 – Aufgaben selbst erledigen, nur kritische Entscheidungen
  unter „Wartet auf Freigabe“; neue Konvention „Datenbank-Last“.
- Datenbank-Last einmal gründlich (Anlass: der Worker von Pultnachbar las alle paar Sekunden die ganze Job-Tabelle):
  - Im Code alles durchgehen, was regelmäßig läuft: Worker-Schleifen, Zeitgeber, Abfragen der Oberfläche in
    Abständen, Kennzahlen, Meldungen. Liest es über einen Index? Schreibt es nur bei Änderung? Fragt eine Liste je
    Zeile nach? Befunde selbst beheben (Index-Migration, Abfrage zusammenfassen, Schreiben nur bei Änderung).
  - `gemeinsam/db/last.sh` lokal laufen lassen (Aufruf im Kopf der Datei; eine Datenbank je Instanz: je Datenbank),
    bis „0 Befunde“. Die echte Datenbank misst ab Fassung 16 die Server-Prüfung; nichts für den Betreiber eintragen.
  - Was die Architektur ändern würde (z. B. Benachrichtigung statt Abfragen in Abständen, neuer Dienst), nur als
    Vorschlag unter „Wartet auf Freigabe“.
- `gemeinsam/LIESMICH.md` „Vorschläge“: keine eigene Rückmeldung an den Betreiber mehr; die Entscheidung steht in
  `AUFGABEN.md` der Fassung, die den Vorschlag umsetzt (oder ablehnt).

## Fassung 14 (12.12.2026)
- In `.claude/settings.json` den SessionStart-Hook aus `gemeinsam/claude-settings.json` übernehmen (Schlüssel `hooks`,
  wörtlich; vorhandene eigene Hooks bleiben). Dann prüft jede Sitzung beim Start, Fortsetzen, `/clear` und nach dem
  Zusammenfassen selbst, ob es eine neue Fassung gibt; die Ausgabe steht im Gespräch. `pruefen/test_claude.py`
  meldet, wenn der Hook fehlt.
- Grundregeln 2.9: Regel 12 nennt den Hook (übernimmt `holen.sh` in `AGENTS.md`).

## Ältere Fassungen
Bis Fassung 13 von allen Apps erledigt (Stand 12.12.2026). Eine neue App übernimmt alles über die Checkliste in
`docs/app-grundregeln.md` und braucht die alten Aufgaben nicht.
