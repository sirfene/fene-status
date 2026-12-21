# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

## Fassung 56 (21.12.2026, Wahlprobe: Feldwerte, Formulare, deaktivierte Möglichkeiten)
Anlass: Vorschläge Gschafft und Pultnachbar 21.12. zum ersten Prüflauf mit `wahlprobe()`:
- Werte von `input`, `textarea` und `select` (bzw. `checked`) zählen zum Zustand: eine Wahl, die ein Feld füllt
  („Ziel aus der Liste“ setzt die Kilometer), ist keine „Wahl ohne Wirkung“ (Gschafft).
- Vorgabe `ohne="[role=dialog], form"`: Felder in Formularen ändern ihren eigenen Wert, keine Ansicht (Pultnachbar).
- Deaktivierte Möglichkeiten werden nicht gewählt (bisher 30 s Wartezeit und Abbruch der Ansicht; Pultnachbar).
Gegenprobe: Feld füllen, Formular und deaktivierte Möglichkeit ohne Befund; „Bereich“ ohne Wirkung weiter gemeldet.
- **Gschafft:** Vorschlag als übernommen eintragen, die Übergangslösung `.entry-form select` aus dem Aufruf von
  `wahlprobe` entfernen, Wahlprobe 0 Befunde.
- **Pultnachbar:** Vorschlag als übernommen eintragen, im Aufruf von `wahlprobe` nur noch eigene Ausnahmen über die
  Vorgabe hinaus angeben (`.page-edit`, falls weiter nötig), Wahlprobe 0 Befunde.
- **Alle anderen:** nur holen.

## Fassung 55 (21.12.2026, Wahlprobe: bewirkt jede Wahl etwas?)
Anlass: Vorschlag Gschafft 21.12. („Balken“ und „Liste“ zeigten bei zwei Kacheln dasselbe; `durchklicken()` sah es
nicht). Grundregeln 3.16 („Oberflächen-Prüfung“).
- `fene_ui.wahlprobe(page, laden, ort, ohne="[role=dialog]")`: je Gruppe von Wahlknöpfen (`fieldset` oder
  `[role=radiogroup]` mit mindestens zwei `aria-pressed`- bzw. `role=radio`-Knöpfen) und je Auswahlfeld außerhalb von
  `ohne` jede Möglichkeit wählen und den Inhalt vergleichen; Befund „Wahl ohne Wirkung“. Ausgenommen: Sortieren,
  `data-wahl-ziel`, Filter mit gleicher Anzahl „(n)“, die Möglichkeit mit leerem Wert („Alle“). Gegenprobe in
  `probe.py` je Fall.
- **Alle Apps mit Oberfläche:** `wahlprobe()` vor dem Release wie `durchklicken()` (eine Größe genügt); eigene
  Ausnahmen über `ohne=` (z. B. Listenwerkzeuge). Wahlen in Leisten mit „Übernehmen“ prüft die App selbst nach
  demselben Muster.
- **Gschafft:** Vorschlag als übernommen eintragen; `tools/wahlprobe.py` auf `fene_ui.wahlprobe` umstellen
  (`seite()` entfällt, `ohne="[role=dialog], .list-tools, .tg"`), `einstellen()` und `alle_kacheln()` bleiben eigen.
- **Pultnachbar:** in die Funktionsprobe aufnehmen; die Zeitraum-Wahl der Statistik (`role=radio`) ist abgedeckt.

## Fassung 54 (21.12.2026, Regeln gestrafft, nichts Neues)
Anlass: Aufräumen nach den Fassungen 49–53 (Wunsch des Betreibers 21.12.). Grundregeln 3.15: „Listen“, „Erklärungen
hinter ?“, „Oberflächen-Prüfung“ und „Statische Apps“ kürzer, Herkunftsangaben entfernt; `stack.md` 13 gestrafft.
Aufgaben der Fassungen 38–52 nach `docs/archiv/aufgaben-38-52.md` der App-Administration (alle Apps auf 52).
- **Alle:** nur holen (`holen.sh` übernimmt den Wortlaut); prüfen, ob die eigene `AGENTS.md` dadurch doppelt wird, und
  Eigenes, das jetzt in den Gemeinsamen Regeln steht, streichen.

## Fassung 53 (21.12.2026, Sicherheits-Review: Signaturkette, Werkzeug-Versionen)
Anlass: Sicherheits-Review 21.12. (Entscheidung des Betreibers: alles beheben; `docs/angriffe.md`). Grundregeln 3.14
(„Deploy“: Digest nach dem Pull vergleichen), `docs/ausfuehrer-schnittstelle.md` „Signaturen der Images“.
- `release/signatur-pruefen.sh`: mit `FENE_RELEASE_IMAGES` ist fehlendes cosign Exit 1 (vorher 3 = nur warnen, der
  Vergleich mit dem Digest des Betreibers entfiel still); je Image eine Zeile `Geprüft: <name>@sha256:<hex>`;
  `mktemp` statt einer vorhersagbaren Temp-Datei. Gegenprobe `pruefen/test_signatur.py`.
- `werkzeuge.py`: Vorgabe nur `x.y.z` und nur bekannte Werkzeuge (der Wert landet in Shell-Befehlen).
- **Alle Apps mit Werkzeug:** nach dem Pull (`docker pull` bzw. `compose pull`) jedes Image mit den Zeilen
  „Geprüft:“ vergleichen (`docker image inspect -f '{{range .RepoDigests}}{{println .}}{{end}}' <image:tag>` muss
  `<name>@<digest>` enthalten), sonst ohne Änderung abbrechen; Vorbild `wie_geprueft` in `deploy/fa` der
  Verwaltung (die Zeilen „Geprüft:“ müssen nicht in der Ausgabe erscheinen). Test mit falschem
  Digest (Abbruch, `.env` unverändert). Playwright-Container: das eigene `tools/` nur lesend einhängen, schreibbar
  nur der Ordner der Fotos.
- **Pultnachbar:** Benutzername und Adresse beim Anlegen und Ändern auch gegen den Köder prüfen
  (`_ensure_unique` in `api/v1/users.py`, `suggest_username` in `services/users.py`), wie Gschafft mit
  `decoy.taken()` über `include_decoy`; heute läuft eine Köder-Adresse auf den eindeutigen Index (Fehler 500 statt
  „bereits vergeben“ – der Unterschied verrät den Köder). Test: Köder-Adresse → 409 wie ein echtes Konto.
- **Gschafft:** nichts zusätzlich (Köder-Filter im Review ohne Befund).

## Ältere Fassungen
Bis Fassung 52 von allen Apps erledigt (Stand 21.12.2026; Aufgaben in `docs/archiv/aufgaben-14-32.md`,
`docs/archiv/aufgaben-33-37.md` und `docs/archiv/aufgaben-38-52.md` der App-Administration). Eine neue App übernimmt
alles über die Checkliste in `docs/app-grundregeln.md` und braucht die alten Aufgaben nicht.
