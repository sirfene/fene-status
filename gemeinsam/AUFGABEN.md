# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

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

## Fassung 37 (15.12.2026, Testumgebung wie die Demo, Leiste statt Zeile, Prüfung mit breiter Schrift)
Anlass: Vorschläge Gschafft und Pultnachbar vom 15.12., Entscheidungen Betreiber 15.12.2026 (E58, E59). Neu:
Grundregeln 3.6 – Konvention „Demo und Testumgebung“ (statt „Demo“), Regel 6 (Passkeys für alle Konten anbieten,
Testumgebung und Demo mit Antippen einer Rolle), Konvention „Leiste statt Formular in der Zeile“, Statusleiste bis ganz
nach oben, Anleitung „als App“. Neu in `gemeinsam/ui`: `schriften.sh` und `schriften.conf` (DejaVu Sans statt der
schmalen Schrift des Playwright-Images), `fene_ui.GROESSEN` (Handy 390 × 844, Laptop 1366 × 850, groß 2560 × 1440),
Regeln `text-neben` (Absatz in einer Reihe neben einem Bedienelement) und `reiter-aktiv` (mehrere aktive Reiter).
- **Alle Apps mit Oberflächen-Prüfung (Pultnachbar, Gschafft, Statusseite):**
  - im Container vor dem Lauf `sh <gemeinsam/ui im Container>/schriften.sh` (wie `gemeinsam/ui/probe.sh`; braucht
    apt, etwa 10 s), Größen aus `fene_ui.GROESSEN`, den großen Bildschirm wirklich prüfen. Neue Befunde beheben
    (mit DejaVu werden Wörter breiter), unpassende Regeln unter `ohne` mit Grund und melden.
  - Gschafft: die Übergänge in eigenen Dateien (`tools/schriften.conf`, eigene Regeln `text-neben` und `reiter`)
    durch die gemeinsamen ersetzen. Die Prüfung „Ändern öffnet eine Leiste“ (`edit_flyout`) bleibt vorerst eure.
- **Pultnachbar und Gschafft:**
  - **Testumgebung wie die Demo** (Konvention „Demo und Testumgebung“): `probe` läuft mit den Demo-Daten und
    Anmeldung durch Antippen einer Rolle, Zurücksetzen um 04:00 und beim Wecken nach über 26 Stunden, nur bei `art`
    `test` oder `demo`; danach den Köder-Datensatz neu anlegen (neue Adresse ist richtig, die Verwaltung ersetzt den
    Köder). Hinweis in Leiste und Anmeldeseite wörtlich wie in der Grundregel. Test: Zurücksetzen nie bei `art`
    `kunde`, Nachholen nach dem Wecken. Gschafft: bestehende `probe` umstellen (`deploy/gs anlegen`, `services/demo.py`;
    ihr Inhalt geht verloren, dort liegen nur Testdaten). Pultnachbar: nur Wortlaut des Hinweises und den Test prüfen.
  - **Passkeys für alle Konten anbieten** (Regel 6, Betreiber 15.12.): wer will, meldet sich mit Passkey an (WebAuthn,
    Bestätigung am Gerät), auch Mitglieder bzw. Beschäftigte; Admins dürfen Passkey statt Authenticator-App nehmen.
    Nicht in Demo und Testumgebung. Pultnachbar: hat bisher nur die Authenticator-App – Passkeys ergänzen, Vorbild
    App-Administration (`backend/src/fene_admin/auth/`) und Gschafft.
  - **Anleitung „als App“:** am iPhone „Safari (Chrome oder Edge gehen auch)“ und wo dort „Teilen“ steckt
    (Gschafft 0.38.2 hat das).
  - **Statusleiste:** oberste Leiste mit deckendem Hintergrund bis ganz nach oben, Text etwa 1,5 rem unter
    `env(safe-area-inset-top)`, als App `position: sticky; top: 0` (Gschafft 0.38.1 hat das).
  - **Leiste statt Formular in der Zeile:** Stellen suchen, an denen Ändern, Details oder „Mehr …“ eine Zeile
    aufklappen, und auf die Leiste umbauen (Gschafft erledigt).
- **Pultnachbar:** Die offenen Abwägungen aus Fassung 35 sind entschieden wie umgesetzt (Notenwart und Dirigent
  bleiben beim Code per Mail, bestehende Sitzungen laufen bis zur nächsten Anmeldung; Passkeys kommen wie oben dazu)
  – aus „Wartet auf Freigabe“ nehmen. Vorschlag „Testumgebung `probe`“ als übernommen in Fassung 37 eintragen.
- **Gschafft:** Vorschläge vom 15.12. als übernommen in Fassung 37 eintragen (Testumgebung, Leiste, Schrift,
  `text-neben`/`reiter-aktiv`, „als App“, Statusleiste); die gemeinsame Prüfung „Leiste“ und die Anleitung „als App“
  als gemeinsamer Teil bleiben vorgemerkt.
- **Statusseite:** nur die Oberflächen-Prüfung wie oben (Schrift, Größen, neue Regeln).

## Fassung 36 (15.12.2026, Köder-Datensatz in jeder Instanz)
Anlass: Betreiber 15.12.2026 – Köder-Adressen von Hand je Instanz skalieren nicht, und ein Köder nur in der
Testumgebung meldet den Abfluss einer einzelnen Kundendatenbank oder Sicherung nicht (E57). Neu: Grundregeln 3.5,
„Köder-Datensatz“; Kennzahl `koeder.adresse_hash` (freiwillig im Vertrag, `gemeinsam/kennzahlen.py`); die
Verwaltung legt den Köder ab 1.37.2 selbst an. Satz in den TOM der AV-Vorlagen (in der Verwaltung, Pultnachbar
2026-12e, Gschafft 2026-12c).
- **Alle Apps mit Werkzeug (Pultnachbar, Gschafft):**
  - **Anlegen:** beim Start jeder Instanz (idempotent, z. B. nach den Migrationen) genau eine erfundene Person in der
    echten Personentabelle (Mitglied bzw. Beschäftigte), Adresse `<vorname>.<nachname><zwei Ziffern>@eingang.feneberg-it.de`,
    zufällig aus unauffälligen Namen, Name passend zur Adresse, ohne Rolle mit Rechten, ohne Passwort und ohne
    Anmeldung. Bleibt bei Umzug und Wiederherstellung gleich (sie steckt in der Sicherung). Kein Zusatz wie „Köder“
    im Namen; die Kennzeichnung nur in einer Spalte, die eure Abfragen ausschließen (wie beim Köder-Konto).
  - **Unsichtbar:** nicht in Listen, Suchen, Zählungen, `accounts`, Kennzahlen, Exporten, Auswertungen, Druck,
    Rücksicherungstest-Zählungen, Freigabe-Empfängern. **Nie Mail an sie** – auch keine Einladung, kein Rundbrief,
    keine Erinnerung (jede Mail an sie löst den Alarm aus). Eine eigene Regel in `AGENTS.md` wie beim Köder-Konto.
  - **Melden:** `koeder.adresse_hash` = die ersten 32 Zeichen (hex) von SHA-256 der kleingeschriebenen Adresse; der
    Kennzahlen-Test prüft das Format.
  - **Tests:** Person entsteht einmal (zweiter Start legt keine zweite an), erscheint in keiner Liste, keiner Zählung
    und keinem Export, Mailversand an alle schließt sie aus, Hash in `kennzahlen` passt.
  - Demo und Testumgebung (werden zurückgesetzt): nach jedem Zurücksetzen neu anlegen. Der Hash ändert sich, die
    Verwaltung ersetzt den Köder der Instanz (kein Anhäufen); die alte Adresse fängt das Muster der Köder im Eingang.
- **Statusseite:** nichts.

## Fassung 35 (15.12.2026, Passkey oder Authenticator-App für Admins)
Anlass: Betreiber 15.12.2026 – ein Code per E-Mail fällt mit dem Postfach. Neu: Grundregeln 3.4, Regel 6: Admins
produktiver Instanzen (und wer Konten oder Rechte anderer ändert) melden sich mit Passkey oder Authenticator-App
(TOTP) an; Testumgebung (`art` test) und Demo sind ausgenommen. Vorbild: App-Administration
(`backend/src/fene_admin/auth/`, Passkey oder Passwort mit TOTP), Gschafft (Büro und Vorgesetzte).
- **Pultnachbar:** für `admin` (und nach eigener Abwägung `archivar`, `dirigent`) Passkey oder Authenticator-App
  verlangen; der Code per E-Mail bleibt für Mitglieder (`MFA_FOR_MEMBERS`) und darf für diese Rollen höchstens noch
  Rückweg beim Einrichten sein. Übergang für bestehende Admins: bei der nächsten Anmeldung einrichten, ohne
  Aussperren (Admin-Zugang über die Verwaltung bleibt der Notweg). TOTP-Geheimnisse verschlüsselt, Passkeys nach
  WebAuthn mit Bestätigung am Gerät. In `probe` und `demo` nicht verlangen. Tests: Admin ohne zweiten Faktor kommt
  nur bis zur Einrichtung; Admin in `probe` ohne; Mitglied unverändert. Stand in die Stand-Datei, offene
  Abwägungen unter „Wartet auf Freigabe“.
- **Gschafft:** prüfen, dass Büro und Vorgesetzte in produktiven Instanzen ohne Passkey oder Authenticator-App nicht
  weiterkommen (Regel 6 neu) und Testumgebung und Demo ausgenommen sind; Ergebnis in die Stand-Datei.
- **Statusseite:** nichts (keine Anmeldung).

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

## Ältere Fassungen
Bis Fassung 32 von allen Apps erledigt (Stand 15.12.2026; Aufgaben 14–32 in `docs/archiv/aufgaben-14-32.md` der
App-Administration). Eine neue App übernimmt alles über die Checkliste in `docs/app-grundregeln.md` und braucht die
alten Aufgaben nicht.
