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
| `pruefen/test_werkzeug.py` | Werkzeug der App nach der Ausführer-Schnittstelle (leere Umgebung, nichts wird wirklich aufgerufen) |
| `pruefen/test_migrationen.py` | veröffentlichte Migrationen unverändert: Arbeitsstand gegen den neuesten lokalen Tag (ohne git übersprungen; der Release-Ablauf prüft gegen origin in `release.py`) |
| `pruefen/test_lizenzen.py` | keine GPL/AGPL in `package-lock.json`, jede direkte Abhängigkeit in `docs/lizenzen.md` |
| `pruefen/test_zwischenspeicher.py` | Gegenprobe zu `release/zwischenspeicher.sh`: Zwischenspeicher von uv, pip oder npm im Image gibt einen Befund |
| `holen.sh`, `regeln.py`, `AUFGABEN.md` | Übernahme (Grundregel 12): neue Fassung holen (nur Veröffentlichtes von `origin/main`), „Gemeinsame Regeln“ in `AGENTS.md`, Aufgaben je Fassung, danach prüfen |
| `pruefen/test_regeln.py` | Gegenprobe zu `regeln.py` |
| `pruefen/test_browser.py` | jedes `docker run` eines Playwright-Images mit `--ulimit core=0` (keine Speicherabzüge im Repo-Ordner, Fassung 12) |
| `pruefen/test_caddy.py` | Caddy-Dateien, die weiterreichen, begrenzen die Größe von Anfragen (Fassung 17) |
| `pruefen/test_laengen.py` | höchstens 800 Zeilen je Programmdatei, 80 je Python-Funktion; Bestehendes in `laengen` der `fene-app.json` (darf nicht wachsen, Fassung 22) |
| `pruefen/test_npm_audit.py` | keine Lücken HIGH/CRITICAL in ausgelieferten npm-Paketen (`npm audit --omit=dev`; ohne npm oder Netz übersprungen, Fassung 22) |
| `DURCHSICHT.md` | feste Liste für die monatliche Durchsicht (Grundregel „Durchsicht“, Fassung 22) |
| `pruefen/test_claude.py` | `.claude/settings.json` mit den Rückfragen und dem SessionStart-Hook aus `claude-settings.json` |
| `db/last.sh`, `db/last.sql` | Datenbank-Last (Grundregeln „Datenbank-Last“): Fremdschlüssel ohne Index, oft ganz gelesene Tabellen; nur lesend, Exit 1 bei Befund; Gegenprobe `pruefen/test_last.py` |
| `aktionen.json` | erlaubte GitHub Actions mit festem Commit |
| `claude-settings.json` | Pflichtteil von `.claude/settings.json`: Push, Tag, Release nur nach Rückfrage beim Betreiber; SessionStart-Hook `holen.sh --pruefen` |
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
- `.claude/settings.json` (eingecheckt) mit mindestens den Rückfragen und dem SessionStart-Hook aus
  `claude-settings.json`.
- Ein Schritt in der CI-Prüfung: `python3 -m unittest discover -s gemeinsam/pruefen`; die Bedingung, die den
  Version-Commit überspringt, beginnt mit `github.workflow != '<Name>' ||` (sonst überspringt sie sich auch im
  Release-Ablauf, der die Prüfung aufruft).
- Den Release-Ablauf nach `release/vorlage-release.yml`; im Werkzeug vor dem Umstellen
  `gemeinsam/release/signatur-pruefen.sh <repo> <images …>` (Exit 1 abbrechen, Exit 3 warnen) und dann die
  Fähigkeit `signatur`.
- Ihre eigenen Prüfungen und Regeln für alles, was nur sie betrifft.

## Übernehmen (Grundregel 12, E46)
Zu Beginn jeder Sitzung `gemeinsam/holen.sh --pruefen` (ruft der SessionStart-Hook auf). Gibt es eine neuere Fassung: `gemeinsam/holen.sh` (übernimmt
auch die „Gemeinsamen Regeln“ in `AGENTS.md` und zeigt die Aufgaben aus `AUFGABEN.md`), Aufgaben erledigen, Prüfungen
grün, committen („Gemeinsam: Fassung …“), Stand eintragen. Ohne Auftrag des Betreibers; Push und Release nach
Grundregel 11. Schlägt danach eine Prüfung fehl, behebt die App die Ursache in ihren eigenen Dateien – nicht in
`gemeinsam/`. Passt eine Regel nicht zur App: als Vorschlag melden.

## Stand für die App-Administration (Pflicht, ab Fassung 13)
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
App); die App trägt sie ein (`Stand: übernommen in Fassung n` oder `Stand: abgelehnt – Grund`).
