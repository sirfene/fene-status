"""Gegenprobe der gemeinsamen UI-Regeln (E36): Jede Regel in ui-regeln.js muss ihren eigenen Fehler melden und
nichts anderes, eine saubere Seite gar nichts. Aufruf nur über gemeinsam/ui/probe.sh (Playwright im Container).
Neue Regel in ui-regeln.js → hier ein Fall dazu; die Probe schlägt fehl, wenn eine Regel keinen Fall hat."""

import re
import sys
from pathlib import Path

import fene_ui
from playwright.sync_api import sync_playwright

RULES = (Path(__file__).resolve().parent / "ui-regeln.js").read_text()
BASE = """<!doctype html><html lang="de"><head><meta charset="utf-8">{head}
<meta name="viewport" content="width=device-width, initial-scale=1"><style>
body {{ margin: 0; font: 16px/1.4 sans-serif; }} main {{ padding: 16px; }}
.card {{ border: 1px solid #ccc; padding: 12px; margin: 8px 0; }}
button, input, select {{ font: inherit; min-height: 44px; min-width: 44px; cursor: pointer; }}
input, select {{ cursor: auto; box-sizing: border-box; }}
</style></head><body><main>{body}</main></body></html>"""
COVER = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
PHONE = {"width": 390, "height": 844}
WIDE = {"width": 1366, "height": 850}

# Regel: (Inhalt von <main>, Optionen, Fenster, zusätzliches <head>)
CASES = {
    "breite": ('<div style="width:2000px">breit</div>', {}, WIDE, ""),
    "erklaerabsatz": (
        '<div class="card" style="width:300px"><p style="font-size:13px">' + "Erklärung in kleiner Schrift. " * 8
        + "</p><button>OK</button></div>",
        {},
        WIDE,
        "",
    ),
    "platzhalter": ('<input style="width:80px" placeholder="Ein sehr langer Platzhaltertext">', {}, WIDE, ""),
    "auswahl": ('<select style="width:80px"><option>Eine sehr lange Auswahl</option></select>', {}, WIDE, ""),
    "auswahl-leer": ('<select style="width:200px"><option></option><option>a</option></select>', {}, WIDE, ""),
    "abgeschnitten": (
        '<p style="width:80px;overflow:hidden;white-space:nowrap">Ein ziemlich langer Satz</p>',
        {},
        WIDE,
        "",
    ),
    "wort": ('<p style="width:60px">Donaudampfschifffahrt</p>', {}, WIDE, ""),
    "karte": (
        '<div class="card" style="width:200px"><input style="width:300px" aria-label="Feld"></div>',
        {},
        WIDE,
        "",
    ),
    "dialog": ('<div role="dialog" style="position:fixed;top:0;left:1300px;width:200px">Dialog</div>', {}, WIDE, ""),
    "flex-shrink": (
        (
            '<div style="display:flex;flex-direction:column;height:100px"><div style="overflow:hidden;height:300px">'
            '<div style="height:300px">Inhalt</div></div></div>'
        ),
        {},
        WIDE,
        "",
    ),
    "rollbalken": ('<div style="height:100px;overflow-y:auto"><div style="height:105px">x</div></div>', {}, WIDE, ""),
    "ios-16px": ('<input style="font-size:14px" aria-label="Feld">', {"handy": True}, PHONE, ""),
    "beschriftung": (
        (
            '<div style="display:grid;grid-template-columns:60px 1fr"><label style="min-width:0">Anhänger/Kipper'
            "</label><span></span></div>"
        ),
        {},
        WIDE,
        "",
    ),
    "ohne-text": ("<button></button>", {}, WIDE, ""),
    "tippziel": ('<button style="min-height:0;height:30px">Klein</button>', {"touch": True}, PHONE, ""),
    "hand": ('<table><tr tabindex="0"><td>Zeile</td></tr></table>', {"klickbar": 'tr[tabindex="0"]'}, WIDE, ""),
    "suchfeld": (
        '<div class="card"><input type="search" style="width:120px" aria-label="Suchen"></div>',
        {"handy": True},
        PHONE,
        "",
    ),
    "statusleiste-stil": (
        "<p>App</p>",
        {},
        PHONE,
        (
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#fff">'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
        ),
    ),
    "statusleiste": (
        '<nav class="nav">Kopf</nav>',
        {},
        PHONE,
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
    ),
    "fokus": (
        (
            '<div tabindex="0" id="f" style="height:600px;outline:2px solid blue">Fläche</div>'
            '<script>document.getElementById("f").focus()</script>'
        ),
        {},
        WIDE,
        "",
    ),
    "datei": ('<input type="file">', {}, WIDE, ""),
    "mehrzahl": ("<p>Noch 1 Tage</p>", {}, WIDE, ""),
    "text-neben": (
        '<div style="display:flex;gap:8px"><p style="margin:0">Erklärung zur Auswahl</p><select aria-label="A"><option>a</option></select></div>',
        {},
        WIDE,
        "",
    ),
    "versetzt": (  # Vorschlag Pultnachbar 17.12.: gestreckter Knopf neben Link in einer umbrechenden Flex-Zeile
        (
            '<div style="display:flex;flex-wrap:wrap;gap:12px"><button style="all:unset;cursor:pointer;height:40px;'
            'display:flex;align-items:center">Fehler melden</button><a href="#" style="padding-top:2px">Kaffee</a></div>'
        ),
        {},
        WIDE,
        "",
    ),
    "reiter-aktiv": (
        '<nav><a class="router-link-exact-active" href="#a">Monat</a> <a aria-current="page" href="#b">Jahr</a></nav>',
        {},
        WIDE,
        "",
    ),
    "felder-versetzt": (
        (
            '<div style="display:grid;grid-template-columns:150px 150px;gap:8px">'
            '<label>Eine sehr lange Beschriftung, die umbricht <input aria-label="a"></label>'
            '<label>Kurz <input aria-label="b"></label></div>'
        ),
        {},
        WIDE,
        "",
    ),
    "farbe": (
        '<div class="x" style="background:red;height:20px" aria-label="Stift"></div>',
        {},
        WIDE,
        "<style>.x { background: white !important }</style>",
    ),
    "schliessen": (
        '<div style="display:flex;width:100%;align-items:center"><span>Leiste</span><button aria-label="Schließen">x</button></div>',
        {},
        WIDE,
        "",
    ),
    "touch-kontext": ("<p>Touch</p>", {"touch": True}, PHONE, ""),
    "wortspalte": (
        (
            '<div style="display:flex;width:340px;gap:8px"><span>Aufträge: 1 in den letzten 24 Stunden mit Warnung '
            'erledigt</span><span style="display:flex;gap:6px;flex:none"><button>Gesehen</button>'
            "<button>Aufträge ansehen</button></span></div>"
        ),
        {},
        WIDE,
        "",
    ),
}
# Zusätzliche Gegenproben (Vorschläge Pultnachbar 10.12.): Regel, Inhalt, Optionen, Fenster, Kopf, erwartete Regeln
EXTRA = [
    (
        "Bild über der Karte",
        '<div class="card" style="width:200px"><img alt="Bild" src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27/%3E" style="width:300px;height:10px;display:block"></div>',
        {},
        WIDE,
        "",
        {"karte"},
    ),
    (
        "Rahmen mit Rand (karte_rand)",
        '<div style="border:1px solid #000;width:200px"><input style="width:300px" aria-label="F"></div>',
        {"karte_rand": True},
        WIDE,
        "",
        {"karte"},
    ),
    (
        "ohne karte_rand kein Rahmen",
        '<div style="border:1px solid #000;width:200px"><input style="width:300px" aria-label="F"></div>',
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "ignorieren je Regel",
        (
            '<div class="card thumbs"><p style="width:80px;overflow:hidden;white-space:nowrap">Ein ziemlich langer'
            ' Satz</p><button style="width:400px">Knopf</button></div><style>.thumbs{width:200px}</style>'
        ),
        {"ignorieren": {"abgeschnitten": ".thumbs"}},
        WIDE,
        "",
        {"karte"},
    ),
    (
        "Touch-Korrektur sichtbar",
        (
            '<button style="min-height:0;height:38px">Klein</button>'
            "<style>@media (pointer: coarse) { button { height: 44px !important } }</style>"
        ),
        {"touch": True},
        PHONE,
        "",
        set(),
    ),
    (
        "Knöpfe einer Reihe versetzt",
        '<div style="display:flex;gap:8px;align-items:flex-start"><button>Eins</button><button style="margin-top:12px">Zwei</button></div>',
        {},
        WIDE,
        "",
        {"felder-versetzt"},
    ),
    (
        "Feld mit versetztem Kasten",
        (
            '<div style="display:flex;gap:8px"><label>A <input aria-label="a"></label>'
            '<label style="margin-top:12px">B <input aria-label="b"></label></div>'
        ),
        {},
        WIDE,
        "",
        {"felder-versetzt"},
    ),
    (
        "Knöpfe ungleich hoch, mittig",
        (
            '<div style="display:flex;gap:8px;align-items:center"><button>Eins</button>'
            '<button style="height:80px">Zwei</button></div>'
        ),
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "feste Leiste oben ohne Abstand",
        '<header style="position:fixed;top:0;left:0;right:0;height:40px">Kopf</header>',
        {"oben": ".nav"},
        PHONE,
        COVER + "<style>.nav { padding-top: env(safe-area-inset-top) }</style>",
        {"statusleiste"},
    ),
    (
        "feste Leiste oben mit Abstand",
        '<header class="nav" style="position:fixed;top:0;left:0;right:0;height:40px">Kopf</header>',
        {},
        PHONE,
        COVER + "<style>.nav { padding-top: env(safe-area-inset-top) }</style>",
        set(),
    ),
    (
        "theme-color weicht vom Kopf ab",
        "<p>App</p>",
        {},
        PHONE,
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#000">',
        {"statusleiste-stil"},
    ),
    (
        "halbdurchsichtiger Kopf über Weiß, theme-color #666666",
        '<header style="position:fixed;top:0;left:0;right:0;background:rgba(0,0,0,.6);height:60px">Kopf</header>',
        {},
        PHONE,
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#666666">',
        set(),
    ),
    (
        "halbdurchsichtiger Kopf über Weiß, theme-color #ffffff",
        '<header style="position:fixed;top:0;left:0;right:0;background:rgba(0,0,0,.6);height:60px">Kopf</header>',
        {},
        PHONE,
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#ffffff">',
        {"statusleiste-stil"},
    ),
    (
        "halbdurchsichtiger Kopf über Weiß, theme-color #000000",
        '<header style="position:fixed;top:0;left:0;right:0;background:rgba(0,0,0,.6);height:60px">Kopf</header>',
        {},
        PHONE,
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#000000">',
        {"statusleiste-stil"},
    ),
    (
        "theme-color je Farbschema",
        "<p>App</p>",
        {},
        PHONE,
        (
            '<meta name="apple-mobile-web-app-capable" content="yes">'
            '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#000">'
            '<meta name="theme-color" media="(prefers-color-scheme: light)" content="#fff">'
        ),
        set(),
    ),
]
EXTRA += [
    (
        "Wortspalte: Knöpfe untereinander (Korrektur)",
        (
            '<div style="display:flex;width:340px;gap:8px"><span>Aufträge: 1 in den letzten 24 Stunden mit Warnung '
            'erledigt</span><span style="display:flex;flex-wrap:wrap;gap:6px;max-width:45%;justify-content:flex-end">'
            "<button>Gesehen</button><button>Aufträge ansehen</button></span></div>"
        ),
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [
    (
        "Erklärabsatz: Merkmalskarte ohne Bedienelement (Vorschlag Gschafft 21.12.)",
        '<div class="card" style="width:300px"><p style="font-size:13px">' + "Funktion in kleiner Schrift. " * 8
        + '</p><a href="#x">Mehr</a></div>',
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [
    (
        "Wort: Achsenbeschriftung im SVG (kein Fehlalarm)",
        (
            '<svg viewBox="0 0 400 50" style="display:block;width:100%"><style>text{font-size:11px}</style>'
            '<text x="3.2" y="45">Fr</text><text x="161" y="45">Sa</text>'
            '<text x="398" y="12" text-anchor="end">Alarm 100 %</text></svg>'
        ),
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [
    (
        f"Suchfeld: Dialog mit Abstand auf dem Inhalt, Feld {breite}",
        (
            '<dialog open style="padding:0;width:350px;box-sizing:border-box"><div style="padding:22px">'
            f'<input type="search" aria-label="Suchen" style="width:{breite}"></div></dialog>'
        ),
        {"handy": True},
        PHONE,
        "",
        want,
    )
    for breite, want in (("100%", set()), ("80%", {"suchfeld"}))
]
EXTRA += [  # versetzt: Korrektur mit baseline und zweizeiliger Name neben einzeiliger Angabe (Pultnachbar 17.12.)
    (
        "Versetzt: Zeile mit align-items: baseline (Korrektur)",
        (
            '<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:baseline"><button style="all:unset;'
            'cursor:pointer;height:40px;display:flex;align-items:center">Fehler melden</button>'
            '<a href="#" style="padding-top:2px">Kaffee</a></div>'
        ),
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "Versetzt: zweizeiliger Name neben „S. 1“ (kein Fehlalarm)",
        (
            '<div style="display:flex;gap:12px;width:160px"><span style="width:100px">Stimme mit einem langen '
            "Namen</span><span>S. 1</span></div>"
        ),
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [  # Vorschlag Pultnachbar 17.12.: offener modaler Dialog bzw. fixierte Leiste im selben Raster
    (
        "Text neben: modaler Dialog im einspaltigen Raster (kein Fehlalarm)",
        (
            '<div style="display:grid;gap:8px"><p style="margin:0">Erklärung zur Stimme</p><button>Stimme</button>'
            '<dialog style="max-height:none;height:90vh"><button>Hinzufügen</button></dialog></div>'
            "<script>document.querySelector('dialog').showModal()</script>"
        ),
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "Text neben: fixierte Leiste im Raster (kein Fehlalarm)",
        (
            '<div style="display:grid;gap:8px"><p style="margin:0">Erklärung zur Liste</p><button>Weiter</button>'
            '<div style="position:fixed;inset:0 0 auto 0;height:400px"><button>Speichern</button></div></div>'
        ),
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [
    (
        "Text neben: Statusmeldung neben Bedienelement ist kein Erklärtext (kein Fehlalarm)",
        '<div style="display:grid;grid-template-columns:auto auto;gap:8px"><p role="status" style="margin:0">Lade Noten … 60 %</p><button>Weiter</button></div>',
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "Text neben: Legende neben Text ist kein Bedienelement (kein Fehlalarm)",
        '<div style="display:flex;gap:8px"><p style="margin:0">Mittel · Spitze</p><span>Legende</span></div>',
        {},
        WIDE,
        "",
        set(),
    ),
]
EXTRA += [  # Fassung 49: Trefferfläche eines „?“ ragt über die Überschrift (kein Befund), ein langes Wort daneben schon
    (
        "wort: ? mit 44-px-Fläche",
        '<h3 style="width:120px;margin:0">Titel <button data-hilfe aria-label="Hilfe" '
        'style="width:44px;height:44px;margin:-11px;padding:0">?</button></h3>',
        {},
        WIDE,
        "",
        set(),
    ),
    (
        "wort: ? und langes Wort",
        '<h3 style="width:120px;margin:0">Donaudampfschifffahrtsgesellschaft <button data-hilfe aria-label="Hilfe" '
        'style="width:44px;height:44px;margin:-11px;padding:0">?</button></h3>',
        {},
        WIDE,
        "",
        {"wort"},
    ),
]
TOUCH = {"tippziel"}  # Fälle, die einen Touch-Kontext brauchen
CLEAN = """<div class="card"><h2>Ordentlich</h2>
<label>Name <input placeholder="Name" style="width:100%"></label>
<label>Art <select><option>Gerät</option></select></label>
<p>1 Tag, 2 Tage, 1 Eintrag.</p><button>Speichern</button>
<input type="search" aria-label="Suchen" style="width:100%"></div>"""


# fene_ui.hilfen() (Fassung 49, Vorschlag Gschafft 20.12.): ein „?“-Baustein mit je einem Fehler, sauber gar nichts
def hilfe_seite(fehler: str = "") -> str:
    """Zwei „?“ mit Erklärung; fehler schaltet je eine Eigenschaft ab bzw. falsch."""
    klein = "width:22px;height:22px;min-width:0;min-height:0" if fehler == "klein" else "width:44px;height:44px"
    links = "calc(100vw - 60px)" if fehler == "rand" else "16px"
    js = """
const F = %r;
document.querySelectorAll('[data-hilfe]').forEach((b, i) => {
  const t = document.getElementById('t' + i);
  const auf = () => { if (F !== 'mehrere') document.dispatchEvent(new Event('hilfe-zu'));
    if (F !== 'zu') { t.hidden = false; if (F !== 'aria') b.setAttribute('aria-expanded', 'true'); } };
  const zu = () => { t.hidden = true; if (F !== 'aria') b.setAttribute('aria-expanded', 'false'); };
  b.addEventListener('click', () => (t.hidden ? auf() : zu()));
  if (F === 'hover') b.addEventListener('mouseenter', auf);
  document.addEventListener('hilfe-zu', zu);
  if (F !== 'esc') document.addEventListener('keydown', e => { if (e.key === 'Escape' && !t.hidden) {
    if (F !== 'leiste') e.stopImmediatePropagation(); zu(); } }, true);
  if (F !== 'daneben') document.addEventListener('pointerdown', e => {
    if (!b.contains(e.target) && !(F === 'mehrere' && e.target.closest('[data-hilfe]'))) zu(); }, true);
});""" % fehler
    knopf = '<p>Begriff <button data-hilfe aria-expanded="false" aria-label="Was heißt {n}?" style="{k}">?</button></p>'
    if fehler == "verdeckt":  # ein Nachbar liegt wirklich über dem rechten Rand der Trefferfläche
        knopf = (
            '<p>Begriff <span style="position:relative;display:inline-block"><button data-hilfe aria-expanded="false" '
            'aria-label="Was heißt {n}?" style="{k}">?</button><i style="position:absolute;left:34px;top:0;'
            'width:20px;height:44px;z-index:2"></i></span></p>'
        )
    text = '<div id="t{i}" data-hilfe-text hidden style="position:fixed;top:{top}px;left:{l};width:200px">Erklärung</div>'
    inhalt = "".join(
        knopf.format(n=n, k=klein) + text.format(i=i, top=200 + 60 * i, l=links) for i, n in enumerate(("A", "B"))
    )
    # Leiste von rechts; bei „leiste“ schließt sie mit Esc (wie in den Apps) und die Erklärung lässt Esc durch
    leiste = (
        "document.addEventListener('keydown', e => e.key === 'Escape' && document.getElementById('l').remove())"
        if fehler == "leiste"
        else ""
    )
    if fehler in ("fussleiste", "verdeckt"):  # „?“ im Fluss weit unten, feste Reiterleiste am unteren Rand
        # das erste „?“ liegt schon sichtbar am unteren Rand unter der Leiste: nur so weit rollen wie nötig rollt nicht
        reiter = '<nav style="position:fixed;bottom:0;left:0;right:0;height:80px;background:#eee">Reiter</nav>'
        return f'<div style="height:770px"></div>{inhalt}<div style="height:1500px"></div>{reiter}<script>{js}</script>'
    return (
        f'<div id="l" role="dialog" aria-label="Leiste" style="position:fixed;top:0;right:0;width:300px">{inhalt}</div>'
        f"<script>{js};{leiste}</script>"
    )


HILFEN = {  # fehler: (erwartete Befunde, touch)
    "": (set(), False),
    "esc": ({"Schließt nicht mit Esc"}, False),
    "daneben": ({"Schließt nicht beim Tippen daneben"}, False),
    "rand": ({"Erklärung ragt aus dem Bildschirm"}, False),
    "hover": ({"Geht schon beim Darüberfahren auf"}, False),
    "mehrere": ({"Mehrere Erklärungen offen"}, False),
    "zu": ({"Geht nicht auf"}, False),
    "aria": ({"aria-expanded nicht true, solange offen"}, False),
    "leiste": ({"Esc schließt auch die Leiste"}, False),
    "klein": ({"Trefferfläche zu klein (22×22)"}, True),
    " touch": (set(), True),
    "fussleiste": (set(), True),  # Vorschlag Pultnachbar 21.12.: zur Mitte rollen, nicht unter die Reiterleiste
    "verdeckt": ({"Trefferfläche zu klein (44×44)"}, True),
}


# fene_ui.durchklicken() (Fassung 49): je Knopf ein Fall, erwartet genau diese Befunde und ein übersprungenes „Löschen“
KLICK_SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8"></head><body style="margin:0;font:16px sans-serif">
<button onclick="o.textContent='geändert'">Zeigen</button>
<button>Nichts</button>
<button onclick="u.textContent='weit unten'">Unten</button>
<button onclick="null.x()">Kaputt</button>
<button onclick="fetch('/api/x')">Laden</button>
<button onclick="d1.hidden=false">Still</button>
<button onclick="d2.hidden=false">Gut</button>
<button onclick="o.remove()">Löschen</button>
<span role="radiogroup"><button role="radio" aria-checked="true">Gewählt</button><button role="radio" aria-checked="false">Ohne</button></span>
<p id="o">oben</p><div style="height:2000px"></div><p id="u">unten</p>
<div id="d1" role="dialog" hidden style="position:fixed;top:40px;left:300px"><form onsubmit="event.preventDefault()"><input name="a"><button>OK</button></form></div>
<div id="d2" role="dialog" hidden style="position:fixed;top:40px;left:300px"><form onsubmit="event.preventDefault();m.hidden=false"><input name="a"><button>OK</button>
<p id="m" role="alert" hidden>Bitte ausfüllen</p></form></div>
</body></html>"""
KLICK_ERWARTET = {
    ("Keine sichtbare Wirkung", "Nichts"),
    ("Wirkung nur unterhalb des Blickfelds", "Unten"),
    ("Leer abgeschickt: keine Meldung, keine Anfrage", "Still"),
    ("HTTP 500 GET", "Laden"),
    ("Keine sichtbare Wirkung", "Ohne"),  # gewählter Radio-Knopf (aria-checked) wird ausgelassen, Pultnachbar 21.12.
}


# fene_ui.wahlprobe() (Fassung 55, 56): je Fall eine Gruppe; erwartet genau diese Befunde
WAHL_SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8"></head><body><main>
<p id="o">-</p><p id="p">-</p><p id="q">-</p>
<fieldset><legend>Darstellung</legend><button aria-pressed="true" onclick="o.textContent='balken'">Balken</button>
<button aria-pressed="false" onclick="o.textContent='liste'">Liste</button></fieldset>
<fieldset><legend>Kaputt</legend><button aria-pressed="true" onclick="p.textContent='x'">A</button>
<button aria-pressed="false" onclick="p.textContent='x'">B</button></fieldset>
<fieldset><legend>Sortieren</legend><button aria-pressed="true">Name</button><button aria-pressed="false">Datum</button></fieldset>
<fieldset data-wahl-ziel><legend>Vorlage</legend><button aria-pressed="true">Büro</button><button aria-pressed="false">Bauhof</button></fieldset>
<fieldset><legend>Filter</legend><button aria-pressed="true">Offen (2)</button><button aria-pressed="false">Erledigt (2)</button></fieldset>
<div role="radiogroup" aria-label="Zeitraum"><button role="radio" aria-checked="true">Monat</button><button role="radio" aria-checked="false">Jahr</button></div>
<label>Bereich <select><option>A</option><option>B</option></select></label>
<label>Jahr <select><option value="">Alle Jahre</option><option>2026</option></select></label>
<label>Ziel <select onchange="km.value=this.value.length"><option>Rathaus</option><option>Bauhof Nord</option></select></label>
<label>km <input id="km" value="0"></label>
<label>Seite <select onchange="q.textContent=this.value"><option>Neu</option><option disabled>Fortsetzung</option><option>Anhang</option></select></label>
<form><label>Stimme <select><option>Sopran</option><option>Alt</option></select></label></form>
<label>Ansicht <select onchange="o.textContent=this.value"><option>eins</option><option>zwei</option></select></label>
<div role="dialog" aria-label="Leiste"><label>In der Leiste <select><option>1</option><option>2</option></select></label></div>
</main></body></html>"""
WAHL_ERWARTET = {"„Kaputt“: „A“ und „B“ zeigen dasselbe", "„Zeitraum“: „Monat“ und „Jahr“ zeigen dasselbe",
                 "„Bereich“: alle 2 Möglichkeiten zeigen dasselbe"}  # fmt: skip


def wahl_probe(browser) -> list:
    page = browser.new_page(viewport=WIDE)
    page.route("http://probe.test/wahl", lambda r: r.fulfill(content_type="text/html", body=WAHL_SEITE))

    def laden() -> None:
        page.goto("about:blank")
        page.goto("http://probe.test/wahl")

    got = {b["text"] for b in fene_ui.wahlprobe(page, laden, warte_ms=50)}
    page.close()
    return [] if got == WAHL_ERWARTET else [f"wahlprobe: erwartet {sorted(WAHL_ERWARTET)}, gemeldet {sorted(got)}"]


def klick_probe(browser) -> list:
    page = browser.new_page(viewport=WIDE)
    page.route("http://probe.test/seite", lambda r: r.fulfill(content_type="text/html", body=KLICK_SEITE))
    page.route("http://probe.test/api/x", lambda r: r.fulfill(status=500, body="kaputt"))

    def laden() -> None:
        page.goto("about:blank")
        page.goto("http://probe.test/seite")

    befunde, geklickt, uebersprungen = fene_ui.durchklicken(page, laden, "", warte_ms=300)
    page.close()
    got = {(b["kind"], b["text"].strip("„“ ")) for b in befunde}
    js = {g for g in got if g[0].startswith("JS-Fehler") and g[1] == "Kaputt"}
    bad = []
    if got - js != KLICK_ERWARTET or len(js) != 1:
        bad.append(f"durchklicken: erwartet {sorted(KLICK_ERWARTET)} + JS-Fehler „Kaputt“, gemeldet {sorted(got)}")
    if uebersprungen != 1:
        bad.append(f"durchklicken: „Löschen“ nicht übersprungen ({uebersprungen})")
    return bad


def main() -> int:
    ids = set(re.findall(r"push\('([a-z0-9-]+)'", RULES))
    bad = [f"Regel ohne Gegenprobe: {i}" for i in sorted(ids - set(CASES))]
    bad += [f"Gegenprobe ohne Regel: {i}" for i in sorted(set(CASES) - ids)]
    with sync_playwright() as p:
        for engine in (p.chromium, p.webkit):
            browser = engine.launch()
            for rule, (body, opts, view, head) in CASES.items():
                page = browser.new_page(viewport=view, has_touch=rule in TOUCH)
                page.set_content(BASE.format(head=head, body=body))
                got = {f["regel"] for f in page.evaluate(RULES, opts)}
                if got != {rule}:
                    bad.append(f"{engine.name:8} {rule:14} erwartet nur „{rule}“, gemeldet: {sorted(got) or 'nichts'}")
                # abgeschaltet über „ohne“ muss die Regel schweigen
                if any(f["regel"] == rule for f in page.evaluate(RULES, opts | {"ohne": {rule: "Probe"}})):
                    bad.append(f"{engine.name:8} {rule:14} meldet trotz „ohne“")
                page.close()
            for label, body, opts, view, head, want in EXTRA:
                page = browser.new_page(viewport=view, has_touch=bool(opts.get("touch")))
                page.set_content(BASE.format(head=head, body=body))
                got = {f["regel"] for f in page.evaluate(RULES, opts)}
                if got != want:
                    bad.append(
                        f"{engine.name:8} {label}: erwartet {sorted(want) or 'nichts'}, gemeldet {sorted(got) or 'nichts'}"
                    )
                page.close()
            for fehler, (want, touch) in HILFEN.items():
                page = browser.new_page(viewport=PHONE if touch else WIDE, has_touch=touch)
                page.set_content(BASE.format(head="", body=hilfe_seite(fehler.strip())))
                got = {f["kind"] for f in fene_ui.hilfen(page, "probe", touch)}
                if got != want:
                    bad.append(f"{engine.name:8} hilfen „{fehler or 'sauber'}“: erwartet {sorted(want)}, gemeldet {sorted(got)}")
                page.close()
            bad += [f"{engine.name:8} {b}" for b in klick_probe(browser)]
            bad += [f"{engine.name:8} {b}" for b in wahl_probe(browser)]
            # Touch bleibt nach ganzseitigem Foto über fene_ui.foto (Vorschlag Gschafft 10.12.: Chromium verliert sie)
            page = browser.new_page(viewport=PHONE, has_touch=True)
            page.set_content(BASE.format(head="", body="<p>Touch</p>" * 200))
            page.screenshot(path="/tmp/probe.png", full_page=True)
            verloren = any(f["regel"] == "touch-kontext" for f in fene_ui.regeln(page, {"touch": True}))
            fene_ui.foto(page, "/tmp/probe.png", True)
            if any(f["regel"] == "touch-kontext" for f in fene_ui.regeln(page, {"touch": True})):
                bad.append(f"{engine.name:8} Touch nach fene_ui.foto verloren")
            print(f"  {engine.name}: Foto ohne fene_ui {'verliert' if verloren else 'behält'} die Touch-Nachbildung")
            page.close()
            # laden(): eine Seite, deren Netz nie ruhig wird, ist ein Befund, kein Abbruch (Fassung 38, Pultnachbar 17.12.)
            page = browser.new_page()
            haengt = []
            page.route("http://probe.test/haengt", lambda route: haengt.append(route))  # nie beantwortet
            page.route("http://probe.test/ruhig", lambda r: r.fulfill(content_type="text/html", body="<p>ruhig</p>"))
            page.route(
                "http://probe.test/laut",
                lambda r: r.fulfill(content_type="text/html", body="<script>fetch('/haengt')</script><p>laut</p>"),
            )
            if fene_ui.laden(page, "http://probe.test/ruhig", "ruhig", 5000) is not None:
                bad.append(f"{engine.name:8} laden(): ruhige Seite meldet einen Befund")
            b = fene_ui.laden(page, "http://probe.test/laut", "laut", 2000)
            if not b or b["kind"] != "Laden ging nicht" or not b["text"].startswith("laut:"):
                bad.append(f"{engine.name:8} laden(): hängende Seite ohne Befund „Laden ging nicht“: {b}")
            if fene_ui.laden(page, "http://probe.test/ruhig", "danach", 5000) is not None:
                bad.append(f"{engine.name:8} laden(): nach dem Hängen geht die nächste Seite nicht")
            # einmal hängen, dann ruhig: mit Wiederholung kein Befund, ohne einer (Fassung 39, Pultnachbar 17.12.)
            zaehler = []
            page.route(
                "http://probe.test/einmal",
                lambda r: (
                    zaehler.append(1),
                    r.fulfill(
                        content_type="text/html",
                        body="<script>fetch('/haengt')</script>" if len(zaehler) % 2 else "<p>ruhig</p>",
                    ),
                ),
            )
            if fene_ui.laden(page, "http://probe.test/einmal", "einmal", 2000) is not None:
                bad.append(f"{engine.name:8} laden(): nach einmaligem Hängen trotz Wiederholung ein Befund")
            if fene_ui.laden(page, "http://probe.test/einmal", "einmal", 2000, versuche=1) is None:
                bad.append(f"{engine.name:8} laden(): ohne Wiederholung kein Befund beim Hängen")
            for r in haengt:  # offene Anfragen beenden, sonst meldet Playwright beim Schließen einen Abbruch
                try:
                    r.abort()
                except Exception:  # noqa: BLE001,S110 – schon beendet
                    pass
            page.close()
            for view, opts in ((WIDE, {}), (PHONE, {"handy": True, "touch": True})):
                page = browser.new_page(viewport=view, has_touch=bool(opts.get("touch")))
                page.set_content(BASE.format(head="", body=CLEAN))
                got = page.evaluate(RULES, opts)
                if got:
                    bad.append(f"{engine.name:8} saubere Seite {view['width']} px meldet: {got}")
                page.close()
            browser.close()
    for b in bad:
        print("⚠", b)
    print(f"{len(ids)} Regeln, {len(bad)} Abweichungen")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
