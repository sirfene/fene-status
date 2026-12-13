# Stand für die App-Administration
Aktualisiert: 2026-12-13
Fassung: 20
Grundregeln: 2.15

## Wartet auf Freigabe des Betreibers
- Push von „Version 0.3.3“ (UI-Prüfung, zwei Darstellungsfehler behoben)

## Zuletzt erledigt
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
