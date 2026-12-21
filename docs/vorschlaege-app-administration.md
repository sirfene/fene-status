# Vorschläge an die App-Administration

Vorlage und Ablauf: `gemeinsam/LIESMICH.md`, „Vorschläge an die App-Administration“.

## 2026-12-13 – Erreichbarkeitsprüfung der Statusseite alle 5 Minuten anstoßen
Stand: übernommen in der App-Administration 1.35.8 (13.12.2026); Gegenprobe ok: Läufe mit `workflow_dispatch`
ab 20:07 UTC alle 5 Minuten, alle „success“; Seite schreibt wieder „alle 5 Minuten“ (0.3.5)
Betrifft: App-Administration `backend/src/fene_admin/services/statusseite.py`, Einstellungen „Statusseite“, Token
Anlass: GitHub startet den Zeitplan `*/5 * * * *` von `.github/workflows/uptime.yml` im Repo der Statusseite kaum:
seit 11.12. nur 3 geplante Läufe (12.12. 06:17 und 22:21, 13.12. 09:42 UTC) statt rund 500. Ausfälle zwischen zwei
Läufen sieht die Seite nicht. Die Seite (0.3.4) nennt deshalb keinen festen Takt und keine Zeit der letzten Prüfung mehr
(`lastUpdated` in `history/` ändert sich nur, wenn Upptime etwas schreibt, nicht bei jeder Prüfung).
Vorschlag: Die App-Administration stößt die Prüfung selbst an, über `workflow_dispatch` (der Ablauf hat den Auslöser
schon; im Repo der Statusseite ist nichts zu ändern).
1. **Token:** Das vorhandene fein eingeschränkte Token (nur dieses Repo, „Issues: Lesen und Schreiben“) zusätzlich
   mit **„Actions: Lesen und Schreiben“**. Nicht „Contents: Schreiben“ (das bräuchte `repository_dispatch` und
   erlaubte, die öffentliche Seite zu ändern). Kein zweites Token. Doku im Kopf von `statusseite.py` nachziehen.
2. **Anstoß** in `statusseite.py`, neue Funktion `anstossen(db, client=None)`, aufgerufen aus `run(db)` nach `sync`
   (eigener `try`, Fehler nur ins Protokoll wie dort):
   - nur mit Token und `status_repo`; nicht auf dem Standby-Knoten und nicht bei `node.passive()` (deckt
     `run_deliver_pending` schon ab);
   - höchstens alle 5 Minuten: Zeitpunkt `dispatch_at` im Zustand `statusseite` (`state`/`_store`) merken, vorher
     nichts tun; nach einem Fehler ebenfalls 5 Minuten warten (kein Dauerfeuer bei falschem Token);
   - `POST {API}/repos/{status_repo}/actions/workflows/uptime.yml/dispatches` mit `{"ref": "main"}` über `_call`
     (gleiche Köpfe wie die Issues); Antwort 204 = gut. 403/404: Fehler „Token ohne Actions-Recht?“ in `error` des
     Zustands, damit die Einstellungsseite ihn zeigt;
   - Zustand zusätzlich `dispatch_ok_at` (letzter Erfolg) für die Anzeige.
   `deliver_pending` läuft bei jeder Meldung eines Ausführers; reicht der Takt dafür nicht sicher für 5 Minuten,
   lieber einen bestehenden Zeitgeber nehmen als einen neuen Dienst (Grundregel 2).
3. **Anzeige:** Einstellungen → Überwachung → Statusseite: „Prüfung zuletzt angestoßen: …“ aus `dispatch_ok_at`,
   Fehler wie bisher. Befund in „Zu tun“, wenn seit 30 Minuten kein Anstoß gelang (Token und Repo gesetzt).
4. **Tests** (`backend/tests/test_statusseite.py`, `httpx.MockTransport`): ruft den richtigen Pfad mit `ref` main;
   zweiter Aufruf innerhalb von 5 Minuten schickt nichts; nach 5 Minuten wieder; 403 setzt `error` und wartet
   ebenfalls; ohne Token oder Repo nichts.
5. **Kosten:** Das Repo der Statusseite ist öffentlich, die rund 290 Läufe am Tag kosten keine Actions-Minuten. Der
   Ablauf hat `concurrency` ohne Abbruch: läuft noch eine Prüfung, wartet höchstens eine weitere.
Gegenprobe: In Actions von `sirfene/fene-status` erscheinen Läufe „Prüfen“ mit Auslöser `workflow_dispatch` im
Abstand von etwa 5 Minuten (`gh run list --workflow uptime.yml --limit 20`), alle mit „success“. Danach kann die
Seite wieder „alle 5 Minuten“ schreiben – das erledigt die Statusseite, sobald hier „übernommen“ steht.

## 2026-12-14 – Datei `VERSION` statischer Apps gegen den Changelog prüfen
Stand: erledigt – war schon erfüllt: `test_versionen` vergleicht `VERSION` (unter `versionen` in
`fene-app.json`) mit dem Changelog (Antwort in Fassung 31; mein Befund „liest kein Test“ war falsch, ich hatte nur
nach dem Dateinamen gesucht). Eigene Regel gestrichen.
Betrifft: `gemeinsam/pruefen/test_changelog.py` (oder eigener Test), Abschnitt „Statische Apps (E45)“
Anlass: Regel-Diät (Fassung 30). Bei statischen Apps steht die Version in `VERSION`; dass sie zur obersten Version im
`CHANGELOG.md` passt, prüft kein Test (`test_changelog` prüft nur das Format, die Datei `VERSION` liest kein Test). Die Statusseite behält dafür eine eigene Regel in `AGENTS.md`.
Vorschlag: Gibt es `VERSION` und `"werkzeug": null`, muss ihr Inhalt der obersten `## [x.y.z]` im Changelog
gleichen (ein Abschnitt „Unveröffentlicht“ darüber ist erlaubt). Gegenprobe: `VERSION` auf 0.0.1 setzen → Befund
„VERSION 0.0.1, Changelog 0.3.6“; zurück → kein Befund. Danach streicht die Statusseite ihre eigene Regel.

## 2026-12-14 – UI-Zähler für Apps ohne Release-Tags
Stand: übernommen in Fassung 32 (Grundregeln 3.2, „Statische Apps“: ohne Release-Tags entfällt der Zähler,
solange jede UI-Prüfung alle Seiten prüft)
Betrifft: `gemeinsam/ui/ui_zaehler.py`, Grundregel „Oberflächen-Prüfung“, Abschnitt „Statische Apps (E45)“
Anlass: Fassung 31. Der Zähler rechnet aus Tags `v*` des Release-Ablaufs. Statische Apps haben keinen
Release-Ablauf und damit keine Tags (Tags nie von Hand), `tools/ui-review-stand` hätte keinen gültigen Wert: der
Zähler schwiege immer. Bei der Statusseite ist das unschädlich, weil `tools/ui-pruefung.sh` bei jedem Lauf alle
Seiten prüft (jeder Lauf ist der große Prüflauf).
Vorschlag: Entweder im Abschnitt „Statische Apps“ festhalten, dass `tools/ui-review-stand` entfällt, wenn jede
UI-Prüfung alle Seiten prüft; oder `ui_zaehler.py` zählt ohne Tags die Commits „Version x.y.z: …“ (Stand dann als
Commit oder Version). Gegenprobe: in diesem Repo `--zeigen` mit Stand `0.3.3` → 0.3.4, 0.3.5, 0.3.6 (alle drei
änderten `index.html` oder `status.js`).

## 2026-12-21 – „Listen“ und `durchklicken()` für Seiten ohne Bedienung
Stand: übernommen in Fassung 51 (Grundregeln 3.12); Gegenprobe ok: keine Knöpfe in `index.html`, `status.js`
erzeugt keine, UI-Prüfung 0 Befunde
Betrifft: Grundregeln 3.11 „Listen“ und „Oberflächen-Prüfung“ (`fene_ui.durchklicken`), Abschnitt „Statische Apps (E45)“
Anlass: Fassung 49/50 in der Statusseite. Die Seite hat keine Knöpfe (nur Verweise), `durchklicken()` hätte nichts zu
klicken. Ihre Listen (zwei Dienste, Wartungen, Meldungen der letzten 90 Tage) sind kurz und nach Zeit geordnet; Suche
und Sortieren nach „Listen“ wären dort Ballast für Besucher.
Vorschlag: Unter „Statische Apps (E45)“ ergänzen: „Listen“ gilt erst ab Listen, die Besucher bedienen oder die über
eine Bildschirmseite wachsen; `durchklicken()` entfällt, solange die Seite keine Knöpfe hat (`button`, `a.btn`,
`[role=button]`). Gegenprobe: `grep -c "<button" index.html` und `status.js` erzeugt keine Knöpfe → 0; die
UI-Prüfung bleibt bei 0 Befunden.
