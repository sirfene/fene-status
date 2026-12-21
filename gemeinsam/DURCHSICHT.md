# Durchsicht (Grundregel „Durchsicht“, Fassung 22)

Feste Liste für jede App: **einmal im Monat** (erste Sitzung im Monat) und **vor größeren Releases** selbst
abarbeiten, ohne Auftrag. Gefahrloses gleich erledigen (eigene Commits, thematisch getrennt). Umbauten, Löschen von
Daten oder Images, neue Abhängigkeiten und alles, was Kosten verursacht, kommen unter „Wartet auf Freigabe“ in
`docs/stand-app-administration.md`. Das Ergebnis steht dort unter „Letzte Durchsicht“ (Datum, Befunde, was offen ist).
Was messbar ist, prüft `gemeinsam/pruefen` ohnehin bei jedem Lauf; die Liste deckt das Übrige ab.

## 1. Aufräumen
- **Repo:** keine verwaisten Dateien (Entwürfe, Bildschirmfotos, Skripte von einmaligen Läufen), `.gitignore`
  deckt Erzeugtes ab, keine großen Dateien im Verlauf neu dazu. Branches ohne offenen Pull Request löschen (fragen).
- **Docker lokal:** `docker system df` – alte Images, Container und Build-Cache der App aufräumen; **Volumes nie
  ohne Freigabe** (dort liegen Daten).
- **Server:** in der App-Administration unter Server → Prüfung den Bereich „Platte“ und „Datenbank“ ansehen; alte
  Images nur nennen, löschen macht der Betreiber (Befehl in die Stand-Datei).

## 2. Programmstruktur
- **Längen:** höchstens 800 Zeilen je Datei, 80 je Python-Funktion (`pruefen/test_laengen.py`). Was in `laengen`
  der `fene-app.json` steht, wenigstens um einen Eintrag kürzen, wenn es ohne Risiko geht (Tests vorher grün).
- **Toter Code:** Funktionen, Endpunkte, Komponenten, Einstellungen und Übersetzungen ohne Aufruf; alte
  Übergangslösungen („bis Fassung …“, „bis Version …“), deren Frist vorbei ist.
- **Doppeltes:** dieselbe Logik an zwei Stellen zusammenführen, wenn es ohne Umbau geht.

## 3. Last und Abfragen
- `gemeinsam/db/last.sh` lokal bis „0 Befunde“ (Konvention „Datenbank-Last“).
- `gemeinsam/db/leerlauf.py` gegen die lokal laufende Demo, mit `--werkzeug`, bis „0 Befunde“ (Grundregel
  „Leerlauf“, ab Fassung 28): Worker, Zeitgeber, Healthcheck und Werkzeug kosten ohne Benutzer fast nichts.
- Listen ohne Abfrage je Zeile (N+1), teure Abrufe der Oberfläche in Abständen nur, wenn sich etwas ändern kann.
- **Protokoll** (ab Fassung 50): jeder schreibende Endpunkt (POST, PUT, PATCH, DELETE) schreibt über seinen Service
  einen Protokolleintrag, außer Vorstufen der Anmeldung, Messwerten und eigenen Ansichten; Lücken schließen.
- **Rückfragen** (ab Fassung 50): jede Bestätigungsfrage ansehen – steht sie vor etwas Umkehrbarem ohne Folgen für
  Dritte, entfällt sie zugunsten einer Meldung (mit „Rückgängig“, wo es geht). Was entfällt, im Changelog nennen.

## 4. Sicherheit
- **ruff S und B fest eingeschaltet** (Python, ab Fassung 24): in `[tool.ruff.lint] select` der App stehen `S` und
  `B`, für Tests `S101`, `S105`, `S106`, `S107`, `S108` in `per-file-ignores` ausgenommen. Befunde beheben oder
  begründet einzeln ausnehmen (`# noqa: S… – Grund`); nur so bleibt die Ausnahme stehen, ohne dass ruff sie als
  unbenutzt meldet (RUF100). Die Durchsicht sieht die Ausnahmen noch einmal an.
- **npm:** `npm audit --omit=dev` prüft `pruefen/test_npm_audit.py` (HIGH/CRITICAL); hier zusätzlich
  `npm audit` mit Entwicklungspaketen und `npm outdated`, Updates ohne Hauptversionssprung gleich.
- **Python:** `uv lock --upgrade`, Updates ohne Hauptversionssprung gleich (wie npm, immer die neuesten); Lücken im
  Image meldet zusätzlich der Release-Ablauf.
- **Rechte je Endpunkt:** jeder Endpunkt hat eine Anmeldung oder ist bewusst offen (Liste der offenen in der
  Stand-Datei); Rollen werden im Backend geprüft, nicht nur in der Oberfläche.
- **Cookies:** `HttpOnly`, `Secure`, `SameSite`; schreibende Anfragen mit Schutz gegen fremde Formulare.
- **Container ohne root** (`USER` im Dockerfile), nur nötige Ports, Speichergrenzen gesetzt.
- Grundregel „Eingaben von außen“ und „Anmeldung unter Last“ an neuen Stellen eingehalten.
- **Angriffsproben:** `python3 gemeinsam/proben/proben.py` gegen die lokal laufende App bis „0 Befunde“ (Angaben
  `proben` in `fene-app.json`, `gemeinsam/LIESMICH.md`); für `gross` und `koepfe` das Web-Image lokal starten.
  Nur gegen den eigenen Rechner – das Werkzeug verweigert öffentliche Adressen. Auch vor größeren Releases.
  Neue Stellen zum Hochladen oder neue Exporte gleich unter `hochladen` bzw. `formel` eintragen.
- **v-html** nur mit Begründung (`pruefen/test_vhtml.py`); bei jeder Stelle nachsehen, ob wirklich nur feste oder
  maskierte Texte hineinkommen.
- **Köder** (ab Fassung 29): Steht jede Instanz mit Köder-Konto da (`KOEDER_KONTEN`), zählt ein Anmeldeversuch damit
  (lokal ausprobieren, `kennzahlen` zeigt `koeder.treffer`)? Netze nach `stack.md` 12: Datenbank ohne Internet.
  Ist der Köder-Datensatz global ausgeblendet (ab Fassung 50) und sieht ihn nur die Köder-Stelle?

## 5. Kosten
- **GitHub Actions:** Minuten des Monats aus den Läufen des Repos schätzen (ohne Abrechnungs-Rechte; `gh` nie um
  den Bereich `user` erweitern):
  `gh api --paginate "repos/<owner>/<repo>/actions/runs?created=>=JJJJ-MM-01" -q '.workflow_runs[]|[.name,.run_started_at,.updated_at]|@tsv'`
  und je Ablauf summieren; die genaue Abrechnung sieht der Betreiber auf der Abrechnungsseite. Läufe, die nichts
  bringen (Doku-Commits, doppelte Prüfungen), abstellen.
- Externe Dienste der App (Mail, Speicher, Registry): nichts Ungenutztes, Fristen in der App-Administration.

## 6. Regeln (vierteljährlich: Januar, April, Juli, Oktober)
- **Regel-Diät** (ab Fassung 29): Jede Regel kostet jede Agenten-Sitzung Kontext, zu viele werden schlechter
  befolgt. Je Regel in `AGENTS.md` (eigene und „Gemeinsame Regeln“) fragen: Hat sie im Quartal etwas verhindert?
  Prüft ein Test oder eine Sperre sie ohnehin (dann reicht ein Satz mit Verweis)? Doppelt sie eine andere? Steht
  Herkunft oder Datum darin (gehört nach `docs/konzept.md`, E33)? Vorschläge zum Kürzen der gemeinsamen Regeln an die
  App-Administration (`docs/vorschlaege-app-administration.md`), eigene Regeln selbst kürzen.

## Ergebnis
In `docs/stand-app-administration.md`:

```markdown
## Letzte Durchsicht
2027-01-04: 3 Befunde behoben (toter Endpunkt, N+1 in der Liste X, Cookie ohne SameSite), 1 wartet auf Freigabe
(alte Images 2.78.x auf s1 löschen).
```
