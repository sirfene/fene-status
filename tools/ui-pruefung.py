"""Oberflächen-Prüfung der Statusseite (E45), Aufruf nur über tools/ui-pruefung.sh.

Ruft jede Seite in den Fenstergrößen aus fene_ui.GROESSEN in Chromium auf (Handy, Laptop, großer Bildschirm) und
als iPhone in WebKit, mit der breiten Schrift aus gemeinsam/ui/schriften.sh, je in drei Lagen:
- „ruhig“: die Messwerte aus history/ im Repo, keine Meldungen
- „lage“: laufende und geplante Wartung, regelmäßige Fenster, vergangene Meldungen, Messung seit 120 Tagen mit
  einzelnen Ausfalltagen (Beispieldaten unten, nur hier); Pultnachbar in laufender Wartung, Gschafft langsam
- „ausfall“: dieselben Daten ohne laufende Wartung, Pultnachbar fällt aus
Meldet die gemeinsamen Regeln aller Apps (gemeinsam/ui/ui-regeln.js), JS-Fehler, Konsolenfehler (auch CSP) und
fehlgeschlagene Anfragen. Fotos nach /shots (tools/shots/). Erwartet: „0 Befunde“.
Auswahl für den Lauf in Teilen (gemeinsam/ui/parallel.py): GROESSEN (handy, laptop, gross, iphone) und TEIL (ruhig,
lage, ausfall), kommagetrennt; ohne Angabe alles. Rollen gibt es nicht (ein Durchgang „gast“).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, "/w/gemeinsam/ui")
import fene_ui  # noqa: E402

BASE = "http://localhost:8000"
SHOTS = Path("/shots")
SEITEN = {"start": "/", "impressum": "/impressum.html", "datenschutz": "/datenschutz.html"}
# Durchgänge: die gemeinsamen Größen und das iPhone in WebKit. Teile (TEIL): die Lagen ruhig, lage, ausfall.
GROESSEN = {**fene_ui.GROESSEN, "iphone": (390, 664)}  # iphone: Gerät „iPhone 13“ in WebKit, Größe nur zur Auswahl

JETZT = datetime.now(timezone.utc)


def iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def tag(tage_zurueck: int) -> str:
    return (JETZT - timedelta(days=tage_zurueck)).strftime("%Y-%m-%d")


def wartung(titel: str, start: datetime, ende: datetime, betrifft: str, regel: str = "", offen: bool = True) -> dict:
    kommentar = f"start: {iso(start)}\nend: {iso(ende)}\nexpectedDown: {betrifft}\n"
    if regel:
        kommentar += f"wiederkehrend: {regel}\n"
    return {"title": titel, "state": "open" if offen else "closed", "labels": [{"name": "maintenance"}],
            "body": f"<!--\n{kommentar}-->\nText", "created_at": iso(start - timedelta(days=2)),
            "closed_at": None if offen else iso(ende)}


def stoerung(titel: str, dienst: str, vor_tagen: float, dauer_min: int | None) -> dict:
    start = JETZT - timedelta(days=vor_tagen)
    return {"title": titel, "state": "open" if dauer_min is None else "closed",
            "labels": [{"name": "status"}, {"name": dienst}], "body": "", "created_at": iso(start),
            "closed_at": None if dauer_min is None else iso(start + timedelta(minutes=dauer_min))}


LAGE_ISSUES = [
    wartung("Neustart nach Sicherheitsupdates", JETZT - timedelta(minutes=10), JETZT + timedelta(minutes=20),
            "pultnachbar", regel="sonntags 03:00–03:30 Uhr"),
    wartung("Demo zurücksetzen", JETZT + timedelta(hours=20), JETZT + timedelta(hours=20, minutes=15),
            "gschafft", regel="täglich 02:00–02:15 Uhr"),
    wartung("Umzug auf neuen Server mit längerem Titel, der auf dem Handy umbrechen muss",
            JETZT + timedelta(days=3), JETZT + timedelta(days=3, hours=2), "pultnachbar, gschafft"),
    wartung("Datenbank aktualisieren", JETZT - timedelta(days=12), JETZT - timedelta(days=12, hours=-1),
            "gschafft", offen=False),
    stoerung("🟥 Pultnachbar is down", "pultnachbar", 0.02, None),
    stoerung("🟨 Gschafft has degraded performance", "gschafft", 0.05, None),
    stoerung("🟥 Pultnachbar is down", "pultnachbar", 40, 35),
    stoerung("🟥 Gschafft is down", "gschafft", 75, 1500),
    # genug für mehr als SICHTBAR (5) vergangene Meldungen, damit „Ältere Meldungen“ erscheint
    stoerung("🟨 Pultnachbar has degraded performance", "pultnachbar", 20, 10),
    stoerung("🟥 Gschafft is down", "gschafft", 30, 5),
    stoerung("🟨 Gschafft has degraded performance", "gschafft", 55, 20),
    stoerung("🟥 Pultnachbar is down", "pultnachbar", 120, 30),  # älter als 90 Tage: ausgeblendet
]
LAGE_YML = {
    "pultnachbar": {"status": "down", "responseTime": 0},
    "gschafft": {"status": "degraded", "responseTime": 2840},
}
LAGE_SUMMARY = [
    {"slug": "pultnachbar", "status": "down", "time": 712, "timeWeek": 640,
     "dailyMinutesDown": {tag(0): 12, tag(40): 35}},
    {"slug": "gschafft", "status": "degraded", "time": 655, "timeWeek": 1280,
     "dailyMinutesDown": {tag(75): 1440, tag(74): 60}},
]


def yml(slug: str, werte: dict) -> str:
    zeilen = {"url": f"${slug.upper()}_URL", "code": 0 if werte["status"] == "down" else 200,
              "lastUpdated": iso(JETZT - timedelta(minutes=3)), "startTime": iso(JETZT - timedelta(days=120)),
              "generator": "Upptime <https://github.com/upptime/upptime>", **werte}
    return "".join(f"{k}: {v}\n" for k, v in zeilen.items())


def daten(route, lage: str) -> None:
    """probe/issues.json immer vorgeben (probe/ ist ignoriert); in „lage“ und „ausfall“ auch history/."""
    url = route.request.url
    if url.endswith("/probe/issues.json"):
        body = [] if lage == "ruhig" else LAGE_ISSUES[1:] if lage == "ausfall" else LAGE_ISSUES
        return route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
    if lage != "ruhig" and url.endswith("/history/summary.json"):
        return route.fulfill(status=200, content_type="application/json", body=json.dumps(LAGE_SUMMARY))
    if lage != "ruhig":
        for slug, werte in LAGE_YML.items():
            if url.endswith(f"/history/{slug}.yml"):
                return route.fulfill(status=200, content_type="text/yaml", body=yml(slug, werte))
    return route.continue_()


def vorgeben(lage: str):
    """Handler mit genau einem Parameter (Playwright übergibt sonst als zweiten die Anfrage)."""
    return lambda route: daten(route, lage)


def optionen(js_groesse: str, touch: bool) -> dict:
    return {"handy": js_groesse == "handy", "touch": touch, "karte": ".karte, dialog, [role=dialog]",
            "oben": ".kopf"}


def meldungen_pruefen(page, lage: str) -> list[str]:
    """Vergangene Meldungen: die neuesten 5 offen, ältere eingeklappt (zum Prüfen aufgeklappt), nichts über 90 Tage."""
    if lage == "ruhig":
        return []
    offen = page.locator("#meldungen-liste > .eintrag").count()
    zu = page.locator("#meldungen-liste > details.mehr .eintrag").count()
    gesamt = 8  # 7 Störungen und 1 Wartung in 90 Tagen
    f = []
    if (offen, zu) != (5, gesamt - 5):
        f.append(f"Meldungen: {offen} offen und {zu} eingeklappt statt 5 und {gesamt - 5}")
    if page.locator("#meldungen-liste summary").count() != 1:
        return f + ["Meldungen: kein Aufklapper „Ältere Meldungen“"]
    if page.inner_text("#meldungen-liste summary") != f"Ältere Meldungen ({gesamt - 5})":
        f.append("Meldungen: Aufklapper falsch beschriftet")
    page.click("#meldungen-liste summary")
    if not page.locator("#meldungen-liste > details.mehr .eintrag").last.is_visible():
        f.append("Meldungen: Aufklappen zeigt die älteren nicht")
    return f


def main() -> int:
    befunde: list[str] = []
    with sync_playwright() as p:
        chromium, webkit = p.chromium.launch(), p.webkit.launch()
        iphone = dict(p.devices["iPhone 13"]) | {"device_scale_factor": 1}
        laeufe = [(g, webkit, iphone, "handy", True) if g == "iphone"
                  else (g, chromium, {"viewport": {"width": w, "height": h}}, g, False)
                  for _, g, (w, h) in fene_ui.durchgaenge(["gast"], GROESSEN)]
        for groesse, engine, opts, js_groesse, touch in laeufe:
            for lage in [x for x in ("ruhig", "lage", "ausfall") if fene_ui.teil(x)]:
                ctx = engine.new_context(**opts, locale="de-DE", timezone_id="Europe/Berlin")
                ctx.route("**/*", vorgeben(lage))
                page = ctx.new_page()
                fehler: list[str] = []
                page.on("pageerror", lambda e, f=fehler: f.append(f"JS-Fehler: {e}"))
                page.on("console", lambda m, f=fehler: m.type == "error" and f.append(f"Konsole: {m.text[:120]}"))
                page.on("requestfailed", lambda r, f=fehler: f.append(f"Anfrage fehlgeschlagen: {r.url}"))
                page.on("response", lambda r, f=fehler: r.status >= 400 and f.append(f"HTTP {r.status}: {r.url}"))
                for name, pfad in SEITEN.items():
                    if lage != "ruhig" and name != "start":
                        continue  # Impressum und Datenschutz lesen keine Daten
                    stelle = f"{groesse}/{lage}/{name}"
                    haengt = fene_ui.laden(page, BASE + pfad, stelle)
                    if haengt:
                        befunde.append(f"{stelle}: {haengt['regel']} – {haengt['kind']}: {haengt['text']}")
                        continue
                    if name == "start":
                        page.wait_for_function("!document.querySelector('#gesamt').classList.contains('laedt')")
                        titel = page.inner_text("#gesamt-titel")
                        erwartet = {"ruhig": "Alle Dienste laufen", "lage": "Wartung: Pultnachbar",
                                    "ausfall": "Störung: Pultnachbar"}[lage]
                        if lage != "ruhig" and titel != erwartet:
                            fehler.append(f"Gesamtzustand „{titel}“ statt „{erwartet}“")
                        fehler.extend(meldungen_pruefen(page, lage))
                    pruefen = fene_ui.regeln(page, optionen(js_groesse, touch))
                    if groesse in ("laptop", "iphone"):  # jedes „?“ (heute keins); andere Größen bringen nichts Neues
                        pruefen += fene_ui.hilfen(page, stelle, touch)
                    for b in pruefen:
                        befunde.append(f"{stelle}: {b['regel']} – {b['kind']}: {b['text']}")
                    befunde.extend(f"{stelle}: {f}" for f in fehler)
                    # erst danach fotografieren: Playwright setzt in WebKit fürs Foto ein Stylesheet ein, das die
                    # CSP der Seite (zu Recht) abweist – diese Konsolenmeldung stammt nicht von der Seite
                    fene_ui.foto(page, str(SHOTS / f"{groesse}-{lage}-{name}.png"), touch)
                    page.wait_for_timeout(100)
                    fehler.clear()
                ctx.close()
        chromium.close()
        webkit.close()
    for b in dict.fromkeys(befunde):
        print(b)
    print(f"{len(dict.fromkeys(befunde))} Befunde")
    return 1 if befunde else 0


if __name__ == "__main__":
    sys.exit(main())
