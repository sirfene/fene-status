# Aufgaben je Fassung

Was eine App nach dem Holen einer neuen Fassung selbst tun muss (E46, Grundregel 12). `gemeinsam/holen.sh` zeigt die
Abschnitte, die neuer sind als die bisherige Fassung der App, und übernimmt die „Gemeinsamen Regeln“ in `AGENTS.md`
selbst. Danach: Prüfungen grün, committen „Gemeinsam: Fassung …“, Stand in `docs/stand-app-administration.md`
eintragen. Push und Release nach Grundregel 11. Das Neueste oben.

## Fassung 40 (17.12.2026, Stand- und Vorschlagsdatei kurz halten)
Anlass: Aufräumen (Betreiber 17.12.); die Stand-Dateien hatten bis zu 200 Zeilen unter „Zuletzt erledigt“, die
Vorschlagsdateien bis zu 27 entschiedene Einträge. Grundregeln unverändert 3.8.
- Neue Prüfung `gemeinsam/pruefen/test_stand.py`: „Zuletzt erledigt“ in `docs/stand-app-administration.md`
  höchstens 40 Zeilen, in `docs/vorschlaege-app-administration.md` höchstens 5 entschiedene Einträge (Stand nicht
  „offen“). Vorgaben in `gemeinsam/LIESMICH.md`.
- **Alle Apps:** unter „Zuletzt erledigt“ nur das Neueste behalten (etwa die letzten zwei, drei Fassungen und
  Releases), Älteres löschen – es steht in git und im Changelog. Was dauerhaft gelten soll (z. B. Messwerte der
  Kapazitätsprobe, Begründungen), vorher in die eigene Doku übernehmen, falls es dort noch fehlt. In der
  Vorschlagsdatei entschiedene Einträge löschen bis auf die neuesten (höchstens 5); offene bleiben.

## Fassung 39 (17.12.2026, Regel „versetzt“, laden() wiederholt)
Anlass: Vorschläge Pultnachbar vom 17.12. (nach Fassung 38). Grundregeln 3.8: nur gestrafft, nichts Neues
(„Oberflächen-Prüfung“: Prüflauf in Teilen und Statusleiste kürzer, der widerlegte Satz zum Verwischen unter iOS
entfällt). Aufgaben der Fassungen 33–37 liegen jetzt im Archiv der App-Administration.
- Neue Regel `versetzt` in `gemeinsam/ui/ui-regeln.js`: Texte nebeneinander in einer Flex-Zeile mit versetzter
  Grundlinie (z. B. ein gestreckter Knopf neben einem Link); nur einzeiliger eigener Text gleicher Schriftgröße,
  Knöpfe bzw. Felder unter sich prüft weiter `felder-versetzt`. Gegenprobe mit Korrektur `align-items: baseline` und
  zweizeiligem Namen neben einer einzeiligen Angabe.
- `fene_ui.laden()` lädt vorher `about:blank` (laufende Downloads der vorigen Seite zählen nicht mehr) und wiederholt
  bei einer Zeitgrenze einmal (`versuche=2`), erst dann der Befund „Laden ging nicht“.
- **Alle Apps mit Oberflächen-Prüfung:** neue Befunde von `versetzt` beheben (meist `align-items: baseline` an der
  Zeile), unpassende unter `ohne` mit Grund und melden. Gegenprobe „parallel = nacheinander“ vergleicht die Befunde
  außer „Laden ging nicht“.
- **Pultnachbar:** eure eigene Regel „Text in einer Zeile versetzt“ in `tools/ui-pruefung.py` entfernen (jetzt
  gemeinsam); Vorschläge vom 17.12. („versetzt“, `laden()`) als übernommen eintragen.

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

## Ältere Fassungen
Bis Fassung 37 von allen Apps erledigt (Stand 17.12.2026; Aufgaben in `docs/archiv/aufgaben-14-32.md` und
`docs/archiv/aufgaben-33-37.md` der App-Administration). Eine neue App übernimmt alles über die Checkliste in
`docs/app-grundregeln.md` und braucht die alten Aufgaben nicht.
