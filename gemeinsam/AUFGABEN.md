# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

## Fassung 57 (25.12.2026, Schutz vor JSON-Bomben – bald releasen)
Anlass: Angriffsproben Runde 4 (`docs/angriffe.md` der App-Administration). Eine einzige Anfrage an die Anmeldung
ohne Konto – eine Liste aus Millionen `{}`, 5 MB (Pultnachbar 30 MB) – brachte jede App über ihre Speichergrenze
(Gschafft: Absturz und Neustart je Anfrage, im Dauerangriff noch 18 % erreichbar; Pultnachbar ebenso). FastAPI
liest den Körper ganz ein, bevor es prüft, und schickt bei 422 die ganze Eingabe zurück. `\ud800` oder `\u0000` in
einem Text gab 500 statt 400 (ohne Konto: falscher Alarm im Wächter, echte Protokolle verdrängt). Grundregeln 3.17
(„JSON-Körper“).
- `schutz.py`: ASGI-Middleware `JsonSchutz` (JSON-Körper über `grenze` → 413 ohne Weiterlesen, Nullzeichen oder
  einzelne Surrogate → 400; Uploads, GET und `ausnahmen` unverändert) und `fehler_422()` (Antwort ohne `input` und
  `ctx`, höchstens 20 Fehler). Gegenprobe `pruefen/test_schutz.py`; neue Probe `jsonbombe` in `proben/proben.py`.
- **Alle Apps mit API:** `gemeinsam/schutz.py` wörtlich ins Backend kopieren (z. B. `backend/src/<paket>/schutz.py`),
  Pfad als `"schutz"` in `fene-app.json`, in `create_app` einbinden wie im Kopf der Datei beschrieben
  (`test_schutz.py` prüft Kopie und Einbindung). Vorher prüfen, ob ein Endpunkt echte JSON-Körper über 1 MB
  bekommt (größte Einrichtung, Notizen, Listen); dann dafür eine eigene, enge Grenze statt einer pauschalen
  Ausnahme. Hochladen ohne `Content-Type` gilt als JSON (so liest es FastAPI): die Oberfläche setzt bei Dateien immer
  einen Typ (Vorbild Gschafft `file.type || "application/octet-stream"`). Tests: Bombe → 413, `\ud800` → 400,
  422 ohne Eingabe. `proben.py jsonbombe` gegen die lokale Demo hinter Caddy: 0 Befunde. Wegen der Schwere bald
  releasen.
- **Pultnachbar:** zusätzlich `offset` in `schemas/common.py` nach oben begrenzen (`/works?offset=9999999999999999999`
  gab 500).
- **Gschafft:** die drei Endpunkte mit `request.stream()` (Profilbild, Belege, Import) senden schon einen Typ; nichts
  zusätzlich.
- Außerdem aufgeräumt, ohne Aufgabe: Herkunftsangaben („ab Fassung …“) aus `DURCHSICHT.md` und `LIESMICH.md`,
  Versionsverlauf aus `docs/ausfuehrer-schnittstelle.md` (heutiger Stand, ältere Ausführer bleiben verstanden),
  Aufgaben 53–56 ins Archiv.

## Ältere Fassungen
Bis Fassung 56 von allen Apps erledigt (Stand 25.12.2026; Aufgaben in `docs/archiv/aufgaben-14-32.md`,
`docs/archiv/aufgaben-33-37.md`, `docs/archiv/aufgaben-38-52.md` und `docs/archiv/aufgaben-53-56.md` der
App-Administration). Eine neue App übernimmt alles über die Checkliste in `docs/app-grundregeln.md` und braucht die
alten Aufgaben nicht.
