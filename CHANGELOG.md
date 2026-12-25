# Changelog

Was sich an der Statusseite `status.feneberg-it.de` getan hat – das Neueste zuerst. Versionen nach
[Semantic Versioning](https://semver.org/lang/de/). Bereiche: Oberfläche, Betrieb, Entwicklung, Dokumentation;
jeder Punkt beginnt mit **Neu**, **Geändert** oder **Behoben**.

## [Unveröffentlicht]

### Entwicklung
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 57 (Grundregeln 3.17).

## [0.3.8] – 2026-12-21

### Oberfläche
- **Geändert:** Von den vergangenen Meldungen sind die neuesten fünf zu sehen, ältere lassen sich aufklappen.

### Entwicklung
- **Neu:** Die Oberflächen-Prüfung prüft das Einklappen älterer Meldungen.
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 56 (Grundregeln 3.16).

## [0.3.7] – 2026-12-21

### Oberfläche
- **Geändert:** Alle Farben der Seite stehen als Variablen an einer Stelle; das Aussehen bleibt gleich.

### Entwicklung
- **Neu:** Die Oberflächen-Prüfung öffnet auf Laptop und iPhone jede Erklärung hinter „?“ (heute gibt es keine).
- **Geändert:** Die Oberflächen-Prüfung läuft mit breiterer Schrift und den gemeinsamen Fenstergrößen (großer
  Bildschirm jetzt 2560 × 1440, Playwright 1.66.1) und lässt sich in Teilen gleichzeitig ausführen; eine hängende Seite ist ein Befund.
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 50 (Grundregeln 3.11);
  eigene Regeln in `AGENTS.md` gekürzt, wo sie die gemeinsamen nur wiederholten oder eine Prüfung sie durchsetzt.

## [0.3.6] – 2026-12-14

### Oberfläche
- **Geändert:** Die Seite lädt die Zustände nur noch alle 5 Minuten neu, solange sie sichtbar ist; beim Zurückkehren
  in einen länger verdeckten Tab sofort.

### Entwicklung
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 28 (Grundregeln 2.17, Regel „Leerlauf“).

## [0.3.5] – 2026-12-13

### Oberfläche
- **Geändert:** Oben steht wieder „Von außen geprüft alle 5 Minuten“: Die Prüfung wird jetzt verlässlich alle
  5 Minuten angestoßen.

## [0.3.4] – 2026-12-13

### Oberfläche
- **Geändert:** Oben steht „Von außen regelmäßig geprüft“ statt „alle 5 Minuten“ und ohne „zuletzt …“: Der
  Zeitplan läuft nicht verlässlich alle 5 Minuten, und die angezeigte Zeit war nicht die der letzten Prüfung.

### Betrieb
- **Geändert:** Alle Abläufe (Prüfung der Erreichbarkeit, Zusammenfassung, Antwortzeiten, CI) mit
  `actions/checkout` v7.0.1 auf Node 24 (Node 20 schaltet GitHub ab).

### Entwicklung
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 27 (Grundregeln 2.16): neue Prüfungen für Längen und
  npm-Lücken, monatliche Durchsicht nach fester Liste, Angriffsproben (für die Statusseite ohne API nicht nötig).
- **Geändert:** Änderungen nur an der Doku (`docs/`) starten keine CI-Prüfung mehr.
- **Geändert:** Kleinigkeiten aus der Durchsicht in `status.js` (doppelte Auswertung der Labels, unbenutzter Pfad).

## [0.3.3] – 2026-12-13

### Oberfläche
- **Behoben:** Bei einer laufenden Wartung stand „Wartung“ in der Karte des Dienstes in einem eigenen Kasten mit
  Rahmen (die Klasse der Wartungskarte galt auch für den Zustand).
- **Behoben:** Auf dem Handy ragte die Überschrift „Datenschutzerklärung“ über den Rand.

### Entwicklung
- **Neu:** Oberflächen-Prüfung `tools/ui-pruefung.sh` mit den gemeinsamen Regeln aus `gemeinsam/ui` (Grundregeln,
  „Statische Apps“): Handy, Laptop, großer Bildschirm und iPhone, je ruhig, mit laufender Wartung und mit Ausfall.

## [0.3.2] – 2026-12-13

### Entwicklung
- **Geändert:** Gemeinsame Teile der Fene-Apps auf Fassung 20: `AGENTS.md` enthält die Gemeinsamen Regeln
  (Grundregeln 2.15) wörtlich, jede Sitzung prüft beim Start auf eine neue Fassung (SessionStart-Hook), Pfade unter
  `~/fene-apps/app-admin`.
- **Neu:** `docs/stand-app-administration.md` mit dem Stand für die App-Administration.

## [0.3.1] – 2026-12-12

### Oberfläche
- **Geändert:** Kein Link mehr auf feneberg-it.de im Kopf (die Website steht noch nicht bereit); das Zeichen oben
  links führt auf die Statusseite selbst. Der Link kommt mit der Landingpage zurück.
- **Geändert:** Ist die Messung jünger als 90 Tage, steht unter den Balken „Messung seit …“ statt „vor 90 Tagen“,
  und statt 7/30/90 Tage zeigt die Karte „Verfügbarkeit seit …“ – keine 100 % für Tage ohne Messung.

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
