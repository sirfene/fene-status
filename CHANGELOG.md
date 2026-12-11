# Changelog

Was sich an der Statusseite `status.feneberg-it.de` getan hat – das Neueste zuerst. Versionen nach
[Semantic Versioning](https://semver.org/lang/de/). Bereiche: Oberfläche, Betrieb, Entwicklung, Dokumentation;
jeder Punkt beginnt mit **Neu**, **Geändert** oder **Behoben**.

## [0.3.0] – 2026-12-11

### Oberfläche
- **Neu:** Abschnitt „Regelmäßige Wartungsfenster“ (z. B. Neustart nach Sicherheitsupdates, Demo zurücksetzen):
  Name, Wochentage und Uhrzeit, betroffene Apps. Läuft ein Fenster gerade, steht es oben als „Wartung läuft“, und
  ein Ausfall darin zeigt „Wartung“ statt „Ausfall“. Regelmäßige Fenster färben weder die 90-Tage-Balken noch
  erscheinen sie unter „Vergangene Meldungen“.

### Betrieb
- **Neu:** Wartungs-Issues mit `wiederkehrend:` im Kommentarblock gelten als regelmäßiges Fenster. Die
  App-Administration legt je Fenster ein Issue an und öffnet es nach dem Ende mit dem nächsten Termin wieder.

## [0.2.0] – 2026-12-11

### Oberfläche
- **Neu:** Eigene Seiten Impressum und Datenschutz (Hosting bei GitHub, Abruf der Messwerte von GitHub, keine
  Cookies, kein Tracking); die Fußzeile verlinkte bisher auf die noch nicht vorhandene Website feneberg-it.de.

## [0.1.0] – 2026-12-11

### Oberfläche
- **Neu:** Statusseite im Erscheinungsbild „Feneberg IT“ (E44, E45): Gesamtzustand, geplante Wartungen, je App
  Zustand, 90-Tage-Verlauf, Verfügbarkeit und Antwortzeit, vergangene Meldungen. Schriften selbst ausgeliefert.

### Betrieb
- **Neu:** Prüfung alle 5 Minuten von außen mit Upptime (nur Prüfen, auf festem Commit); je App eine Adresse, als
  Repo-Geheimnis. Wartungen als Issue mit Label `maintenance`.

### Entwicklung
- **Neu:** Gemeinsame Teile, `fene-app.json` als statische App, CI mit den gemeinsamen Prüfungen.
