# Gemeinsame Teile aller Fene-Apps (E36)

Quelle: fene-app-admin `gemeinsam/`. Jede App hat davon eine **wörtliche Kopie** im eigenen Repo unter `gemeinsam/`
und ändert darin nie etwas. Fassung: `gemeinsam/FASSUNG`. Warum so: `docs/konzept.md` der App-Administration, E36.

| Datei | Wozu |
|---|---|
| `holen.sh` | Kopie aus `~/fene-app-admin` übernehmen (nur Veröffentlichtes von `origin/main`), danach prüfen |
| `pruefen/` | Prüfungen, die jede App in ihrer CI ausführt: `python3 -m unittest discover -s gemeinsam/pruefen` (nur Standardbibliothek, ab Python 3.9) |
| | Unter macOS überspringt das die Werkzeug-Prüfungen (nur Linux). Lokal wie in der CI: `sh gemeinsam/pruefen/container.sh` (mit git, sonst überspringt `test_migrationen`) |
| `pruefen/test_changelog.py` | Changelog: Versionen, Bereiche, **Neu**/**Geändert**/**Behoben** |
| `pruefen/test_versionen.py` | eine Version an allen Stellen und im Changelog |
| `pruefen/test_ci.py` | CI-Abläufe: ein Job, Abbruch älterer Läufe, Doku startet nichts, „Version …“ nicht doppelt; Release beim Version-Commit auf main mit Prüfung, Lückenprüfung, Signatur und Tag aus `release/`; Aktionen nur aus `aktionen.json`; statische App (`ci.release` null, E45) ohne Release-Regeln |
| `pruefen/test_werkzeug.py` | Werkzeug der App nach der Ausführer-Schnittstelle (leere Umgebung, nichts wird wirklich aufgerufen) |
| `pruefen/test_migrationen.py` | veröffentlichte Migrationen unverändert: Arbeitsstand gegen den neuesten lokalen Tag (ohne git übersprungen; der Release-Ablauf prüft gegen origin in `release.py`) |
| `pruefen/test_lizenzen.py` | keine GPL/AGPL in `package-lock.json`, jede direkte Abhängigkeit in `docs/lizenzen.md` |
| `pruefen/test_zwischenspeicher.py` | Gegenprobe zu `release/zwischenspeicher.sh`: Zwischenspeicher von uv, pip oder npm im Image gibt einen Befund |
| `pruefen/test_claude.py` | `.claude/settings.json` mit den Rückfragen aus `claude-settings.json` |
| `aktionen.json` | erlaubte GitHub Actions mit festem Commit |
| `claude-settings.json` | Pflichtteil von `.claude/settings.json`: Push, Tag, Release nur nach Rückfrage beim Betreiber |
| `release/` | Schritte des Release-Ablaufs (E38, E39): `release.py version` (auch: veröffentlichte Migrationen unverändert), `luecken.sh` (grype, vorher `zwischenspeicher.sh`: kein Zwischenspeicher der Paketverwaltung im Image, und `lizenzen.py`: keine GPL/AGPL-Python-Pakete im Image), `signieren.sh` und `signatur-pruefen.sh` (cosign keyless), `tag-setzen.sh`, `cosign-holen.sh`; feste Fassungen in `werkzeuge.env`; Vorlage `vorlage-release.yml` |
| `ui/ui-regeln.js` | gemeinsame Regeln der Oberflächen-Prüfung; Gegenprobe `ui/probe.sh` |
| `ui/fene_ui.py` | Aufruf aus Playwright: `regeln(page, optionen)`, `foto(page, pfad, touch)` (stellt die Touch-Nachbildung nach ganzseitigen Fotos wieder her) |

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
- `.claude/settings.json` (eingecheckt) mit mindestens den Rückfragen aus `claude-settings.json`.
- Ein Schritt in der CI-Prüfung: `python3 -m unittest discover -s gemeinsam/pruefen`; die Bedingung, die den
  Version-Commit überspringt, beginnt mit `github.workflow != '<Name>' ||` (sonst überspringt sie sich auch im
  Release-Ablauf, der die Prüfung aufruft).
- Den Release-Ablauf nach `release/vorlage-release.yml`; im Werkzeug vor dem Umstellen
  `gemeinsam/release/signatur-pruefen.sh <repo> <images …>` (Exit 1 abbrechen, Exit 3 warnen) und dann die
  Fähigkeit `signatur`.
- Ihre eigenen Prüfungen und Regeln für alles, was nur sie betrifft.

## Übernehmen
`gemeinsam/holen.sh`, dann committen („Gemeinsam: Fassung …“). Schlägt danach eine Prüfung fehl, behebt die App die
Ursache in ihren eigenen Dateien – nicht in `gemeinsam/`. Passt eine Regel nicht zur App: als Vorschlag melden.

## Vorschläge an die App-Administration (Pflicht)
Findet eine App eine Lücke, einen Fehlalarm oder eine bessere Lösung in den gemeinsamen Teilen, den Grundregeln oder
den Verträgen, oder eine eigene Regel, die jede App treffen könnte:
1. Eintrag in `docs/vorschlaege-app-administration.md` der App (Vorlage unten). `tools/abgleich.py` der
   App-Administration liest diese Datei bei jedem Abgleich und zeigt offene Vorschläge an.
2. Zusätzlich in der Rückmeldung an den Betreiber ein Abschnitt „Vorschlag an die App-Administration“.
3. Bis zur Entscheidung nichts in `gemeinsam/` ändern; eine Übergangslösung nur in eigenen Dateien.

```markdown
## 2026-12-10 – Kurzer Titel
Stand: offen
Betrifft: gemeinsam/ui/ui-regeln.js (oder Grundregel …, Schnittstelle …)
Anlass: was passiert ist (Befund, Version)
Vorschlag: was geändert werden soll, mit Gegenprobe (wie man sieht, dass es wirkt)
```
Die Entscheidung kommt als Auftrag über den Betreiber zurück (die App-Administration ändert nie etwas im Repo einer
App); die App trägt sie ein (`Stand: übernommen in Fassung n` oder `Stand: abgelehnt – Grund`) und übernimmt die
nächste Fassung.
