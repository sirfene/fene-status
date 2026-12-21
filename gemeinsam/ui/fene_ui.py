"""Hilfen der Oberflächen-Prüfung aller Fene-Apps mit Playwright (E36), Teil von gemeinsam/.

    import sys; sys.path.insert(0, "<Pfad zu gemeinsam/ui>")
    import fene_ui
    fene_ui.foto(page, "shots/start.png", touch)   # statt page.screenshot(…)
    befunde = fene_ui.regeln(page, {"handy": …, "touch": touch, …})

Warum foto(): Chromium verliert bei page.screenshot(full_page=True) die Touch-Nachbildung des Kontexts (danach
navigator.maxTouchPoints 0 und pointer: fine, bis die Seite geschlossen wird; Playwright 1.46 und 1.49, Vorschlag
Gschafft 10.12.2026). Jede weitere Seite würde ohne Touch geprüft. foto() schaltet sie danach wieder ein.

Großer Prüflauf in Teilen (Fassung 38, Vorschlag Pultnachbar 17.12.2026): durchgaenge() und teil() lesen ROLLEN,
GROESSEN und TEIL aus der Umgebung, laden() macht aus einer hängenden Seite einen Befund statt eines Abbruchs;
gemeinsam/ui/parallel.py startet die Teile gleichzeitig und gibt die Befunde zusammen aus.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

REGELN = (Path(__file__).resolve().parent / "ui-regeln.js").read_text(encoding="utf-8")
# Gemeinsame Prüfgrößen (Grundregel „Oberflächen-Prüfung“, Fassung 37): Handy, Laptop, großer Bildschirm
GROESSEN = {"handy": (390, 844), "laptop": (1366, 850), "gross": (2560, 1440)}
_CDP: dict = {}  # eine CDP-Sitzung je Seite: die Nachbildung gilt nur, solange die Sitzung offen ist


def regeln(page, optionen: dict | None = None) -> list:
    """Gemeinsame Regeln auf der Seite ausführen; Ergebnis: Liste von {regel, kind, text}."""
    return page.evaluate(REGELN, optionen or {})


def touch_an(page) -> None:
    """Touch-Nachbildung in Chromium wieder einschalten (andere Browser verlieren sie nicht)."""
    if page.context.browser.browser_type.name != "chromium":
        return
    if page not in _CDP:
        _CDP[page] = page.context.new_cdp_session(page)
        page.on("close", lambda p: _CDP.pop(p, None))
    _CDP[page].send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 1})


def foto(page, pfad: str, touch: bool, ganz: bool = True) -> None:
    """Bildschirmfoto; bei touch danach die Touch-Nachbildung wiederherstellen."""
    page.screenshot(path=str(pfad), full_page=ganz)
    if touch:
        touch_an(page)


def _liste(name: str) -> list:
    return [x.strip() for x in os.environ.get(name, "").split(",") if x.strip()]


def durchgaenge(rollen: list, groessen: dict | None = None) -> list:
    """Durchgänge (rolle, name, (breite, höhe)) dieses Laufs. ROLLEN und GROESSEN aus der Umgebung (kommagetrennt)
    wählen aus, ohne Angabe alle; ein unbekannter Name bricht ab, damit ein Tippfehler nicht still Teile auslässt."""
    groessen = GROESSEN if groessen is None else groessen
    wahl_r, wahl_g = _liste("ROLLEN") or list(rollen), _liste("GROESSEN") or list(groessen)
    falsch = [x for x in wahl_r if x not in rollen] + [x for x in wahl_g if x not in groessen]
    if falsch:
        raise ValueError(f"Unbekannt in ROLLEN/GROESSEN: {', '.join(falsch)}")
    return [(r, g, groessen[g]) for r in rollen if r in wahl_r for g in groessen if g in wahl_g]


def teil(name: str) -> bool:
    """Läuft dieser Teil? TEIL aus der Umgebung (kommagetrennt), ohne Angabe alle Teile."""
    wahl = _liste("TEIL")
    return not wahl or name in wahl


def laden(page, url: str, ort: str = "", zeit_ms: int = 30000, versuche: int = 2) -> dict | None:
    """Seite aufrufen und warten, bis das Netz ruhig ist. Vorher about:blank, damit laufende Anfragen der vorigen
    Seite (Downloads nach einem Klick) nicht mitzählen; bei einer Zeitgrenze einmal wiederholen (Vorschlag
    Pultnachbar 17.12.). Gelingt es nicht: Befund {regel: "laden", kind: "Laden ging nicht", text} statt einer
    Ausnahme, damit der Lauf weitergeht."""
    grund = ""
    for _ in range(max(1, versuche)):
        try:
            page.goto("about:blank")
            page.goto(url, timeout=zeit_ms)
            page.wait_for_load_state("networkidle", timeout=zeit_ms)
            return None
        except Exception as e:  # noqa: BLE001 – jede Art von Hängen soll ein Befund sein
            grund = (str(e).splitlines() or [type(e).__name__])[0][:120]
    return {"regel": "laden", "kind": "Laden ging nicht", "text": f"{ort or url}: {grund}"}


# Erklärung hinter „?“ (Grundregeln 3.10, Fassung 49, Vorschlag Gschafft 20.12.2026). Vertrag für jede App:
# der Knopf trägt data-hilfe, aria-expanded und einen Namen; die offene Erklärung trägt data-hilfe-text.
HILFE_TEXT = "[data-hilfe-text]:visible"
_DANEBEN = """() => { for (const t of ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'])
  document.body.dispatchEvent(new (t.startsWith('pointer') ? PointerEvent : MouseEvent)(t, {bubbles: true})) }"""

# Trefferfläche: trifft ein Tippen 21 px links, rechts, über und unter der Mitte noch den Knopf? So zählt auch eine
# unsichtbare Vergrößerung (::after) und eine, die ein Nachbar verdeckt, nicht. Ergebnis: "" oder die Größe des Knopfs.
_TREFFER = """k => { const r = k.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
  const ok = [[-21, 0], [21, 0], [0, -21], [0, 21]].every(([dx, dy]) => {
    const e = document.elementFromPoint(x + dx, y + dy); return e && (e === k || k.contains(e)); });
  return ok ? '' : Math.round(r.width) + '×' + Math.round(r.height) }"""


def _frei(k) -> bool:
    """Lässt sich k gerade antippen? Verdeckt die offene Erklärung das nächste „?“, entfällt die Probe „nur eins offen“."""
    try:
        k.click(timeout=1000, trial=True)
        return True
    except Exception:  # noqa: BLE001
        return False


def _offen(page) -> int:
    return page.locator(HILFE_TEXT).count()


def hilfen(page, ort: str = "", touch: bool = False, hoechstens: int = 12) -> list:
    """Jedes sichtbare „?“ (data-hilfe) öffnen: geht auf, liegt ganz im Bildschirm (waagrecht), schließt mit Esc (nur
    die Erklärung, nicht die Leiste darum) und beim Tippen daneben, nicht beim Darüberfahren, nur eins offen, auf
    Touch-Geräten 44 px Trefferfläche. Ist eine Leiste (role=dialog) offen, nur deren „?“.
    Ergebnis wie regeln(): Liste von {regel: "hilfe", kind, text}."""
    befunde: list = []

    def melde(kind: str, name: str) -> None:
        befunde.append({"regel": "hilfe", "kind": kind, "text": f"{ort}: {name}" if ort else name})

    def warte(ms: int = 150) -> None:  # manche rücken die Erklärung nach dem Öffnen erst in den Bildschirm
        page.wait_for_timeout(ms)

    def daneben() -> None:
        page.evaluate(_DANEBEN)
        warte(100)

    leisten = page.locator("[role=dialog]:not([data-hilfe-text]):visible")
    if _offen(page):  # schon offen (die App-Prüfung hat eines für ihr Foto geöffnet): erst schließen
        daneben()
    leiste = leisten.count()
    bereich = leisten.last if leiste else page
    knoepfe = bereich.locator("[data-hilfe]:visible").element_handles()[:hoechstens]
    breite = page.evaluate("Math.min(innerWidth, document.documentElement.clientWidth)")

    def esc(name: str) -> bool:
        """Esc drücken; False, wenn dabei die Leiste darum zugeht (dann ist der Rest dieser Seite nicht prüfbar)."""
        page.keyboard.press("Escape")
        warte(100)
        if leiste and leisten.count() < leiste:
            melde("Esc schließt auch die Leiste", name)
            return False
        return True

    for n, k in enumerate(knoepfe):
        name = k.get_attribute("aria-label") or (k.inner_text() or "?").strip()
        try:
            # zur Mitte: am Rand liegt sonst eine feste Leiste (Reiter am Handy) darüber (Vorschlag Pultnachbar 21.12.)
            k.evaluate("e => e.scrollIntoView({block: 'center'})")
            warte(100)  # wer beim Rollen schließt, soll nicht das Öffnen danach treffen
            if touch:
                klein = k.evaluate(_TREFFER)
                if klein:
                    melde(f"Trefferfläche zu klein ({klein})", name)
            if n == 0 and not touch:
                k.hover()
                warte(300)
                if _offen(page):  # weitere Proben wären vom Darüberfahren verfälscht (der Baustein ist bei allen gleich)
                    melde("Geht schon beim Darüberfahren auf", name)
                    page.mouse.move(0, 0)
                    daneben()
                    break
            k.click(timeout=2000)
            warte()
            offen = _offen(page)
            if offen != 1:
                melde("Geht nicht auf" if not offen else "Mehrere Erklärungen offen", name)
                if offen:
                    daneben()
                continue
            r = page.locator(HILFE_TEXT).first.bounding_box()
            if r and (r["x"] < -0.5 or r["x"] + r["width"] > breite + 0.5):
                melde("Erklärung ragt aus dem Bildschirm", name)
            if k.get_attribute("aria-expanded") != "true":
                melde("aria-expanded nicht true, solange offen", name)
            if n + 1 < len(knoepfe) and _frei(knoepfe[n + 1]):  # nur eins offen: das nächste „?“ schließt dieses
                knoepfe[n + 1].click(timeout=2000)
                warte()
                if _offen(page) > 1:
                    melde("Mehrere Erklärungen offen", name)
                daneben()
                if _offen(page) and not esc(name):
                    break
                k.click(timeout=2000)
                warte()
            if not esc(name):
                break
            if _offen(page):
                melde("Schließt nicht mit Esc", name)
                daneben()
            if not _offen(page):
                k.click(timeout=2000)
                warte()
                daneben()
                if _offen(page):
                    melde("Schließt nicht beim Tippen daneben", name)
                    if not esc(name):
                        break
            k.evaluate("e => e.blur()")  # kein Fokusrahmen im Foto
        except Exception as e:  # noqa: BLE001 – ein „?“, das sich nicht bedienen lässt, ist ein Befund
            zeilen = str(e).splitlines() or ["?"]
            grund = next((z.strip() for z in zeilen if "intercepts pointer events" in z), zeilen[0])
            melde(f"Lässt sich nicht bedienen ({grund[:120]})", name)
    # neues Layout erzwingen: WebKit zählt die geschlossene Erklärung sonst noch zum Überlauf ihres Absatzes, und
    # spätere regeln() melden „wort“ (Vorschlag Gschafft 21.12.)
    page.evaluate("() => { const s = document.documentElement.style, d = s.display; s.display = 'none'; "
                  "void document.documentElement.offsetHeight; s.display = d }")
    return befunde


# Durchklicken: wirkt jeder Knopf? (Grundregeln 3.10, Fassung 49; aus der Funktionsprobe der Verwaltung 20.12.2026)
# Nie geklickt wird, was löscht, verschickt, umschaltet oder auf Servern etwas auslöst. Eigene Wörter: nie=re.compile(…)
NIE = re.compile(
    r"löschen|entfernen|stornier|archivier|abmelden|stilllegen|senden|schicken|umschalten|sperren|zurücksetzen|"
    r"wiederherstell|neustart|neu starten|sichern|update|hotfix|anhalten|ruhen|wecken|übernehm|umzug|abgeben|"
    r"aktualisieren|abrufen|abgleichen|probe|testmail|einspielen|freigeben|bezahlt|versendet|erledigt|gesehen|"
    r"zurückstellen|zurückholen|anlegen$|erzeugen$|hochladen$|erstellen$|speichern|einfügen$|ausführen|starten|"
    r"abschließen|bestätigen|unterschreiben|buchen|bezahlen|kaufen|kündigen",
    re.I,
)
KNOEPFE = "button:visible, a.btn:visible, [role=button]:visible"
LEISTEN = "[role=dialog], dialog[open], .drawer, [data-hilfe-text]"
_ZUSTAND = """leisten => {
  const h = innerHeight
  const vis = [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && e.checkVisibility())
  const txt = l => l.map(e => (e.textContent || '') + (e.value || '') + (e.className || '')).join('|')
  return {oben: txt(vis.filter(e => { const r = e.getBoundingClientRect(); return r.bottom > 0 && r.top < h })),
          unten: txt(vis.filter(e => e.getBoundingClientRect().top >= h)),
          leisten: [...document.querySelectorAll(leisten)].filter(e => e.checkVisibility()).length, url: location.href,
          an: [...document.querySelectorAll('[aria-sort], [aria-expanded], [aria-pressed], [aria-selected], [aria-checked]')]
                .map(e => e.getAttribute('aria-sort') + e.getAttribute('aria-expanded') + e.getAttribute('aria-pressed')
                          + e.getAttribute('aria-selected') + e.getAttribute('aria-checked')).join()}
}"""
_GEWAEHLT = """e => ['aria-pressed', 'aria-selected', 'aria-checked'].some(a => e.getAttribute(a) === 'true') || !!e.getAttribute('aria-current')
  || /(^|\\s)(on|sel|active)(\\s|$)/.test(e.className)"""


def _name(k) -> str:
    return " ".join((k.inner_text().strip() or k.get_attribute("aria-label") or k.get_attribute("title") or "?").split())[:50]


def durchklicken(page, laden, ort: str = "", nie: re.Pattern = NIE, api: str = "/api/", leisten: str = LEISTEN,
                 warte_ms: int = 700) -> tuple[list, int, int]:  # fmt: skip
    """Jeden sichtbaren Knopf der Seite einzeln klicken, vor jedem Klick laden() (lädt die Seite frisch). Befunde
    {regel: "wirkung", kind, text}: keine sichtbare Wirkung, Wirkung nur unterhalb des Blickfelds, JS-Fehler, Antwort
    der API mit 4xx/5xx; öffnet ein Knopf eine Leiste mit Formular, wird es leer abgeschickt und muss eine Meldung
    zeigen ([role=alert]) oder eine Anfrage schicken. Übersprungen: Wörter aus nie, Verweise auf andere Seiten, schon
    gewählte Reiter, deaktivierte Knöpfe, ungültige Formulare (der Browser meldet am Feld). Bestätigungen (confirm)
    werden abgelehnt und zählen als Wirkung. Ergebnis: (befunde, geklickt, übersprungen)."""
    befunde: list = []
    ereignisse: list = []
    anfragen: list = []
    geklickt = uebersprungen = 0

    def melde(kind: str, knopf: str) -> None:
        befunde.append({"regel": "wirkung", "kind": kind, "text": f"{ort} „{knopf}“" if ort else f"„{knopf}“"})

    hoerer = {
        "pageerror": lambda e: ereignisse.append(f"JS-Fehler: {e}"),
        "response": lambda r: api in r.url and r.status >= 400 and ereignisse.append(f"HTTP {r.status} {r.request.method}"),
        "request": lambda r: api in r.url and anfragen.append(r.method),
        "dialog": lambda d: (ereignisse.append("Dialog"), d.dismiss()),
    }
    for art, f in hoerer.items():
        page.on(art, f)
    try:
        laden()
        namen = [_name(k) for k in page.locator(KNOEPFE).all()]
        for i, kurz in enumerate(namen):
            if nie.search(kurz):
                uebersprungen += 1
                continue
            laden()
            k = page.locator(KNOEPFE).nth(i)
            if i >= page.locator(KNOEPFE).count() or _name(k) != kurz:
                continue  # Seite hat sich verschoben (Daten neu geladen)
            href = k.get_attribute("href")
            if (href and not href.startswith("#")) or k.evaluate(_GEWAEHLT) or k.is_disabled():
                continue
            if k.evaluate("e => e.type === 'submit' && !!e.form && !e.form.checkValidity()"):
                continue
            vor = page.evaluate(_ZUSTAND, leisten)
            ereignisse.clear()
            anfragen.clear()
            try:
                k.click(timeout=3000)
            except Exception:  # noqa: BLE001 – einmal frisch versuchen (Seite lädt gerade nach)
                laden()
                k = page.locator(KNOEPFE).nth(i)
                vor = page.evaluate(_ZUSTAND, leisten)
                try:
                    k.click(timeout=5000)
                except Exception as e:  # noqa: BLE001
                    melde(f"Lässt sich nicht klicken ({(str(e).splitlines() or ['?'])[0][:80]})", kurz)
                    continue
            geklickt += 1
            page.wait_for_timeout(warte_ms)
            nach = page.evaluate(_ZUSTAND, leisten)
            for e in ereignisse:
                if e != "Dialog":
                    melde(e[:160], kurz)
            if not (anfragen or ereignisse or any(nach[x] != vor[x] for x in ("leisten", "url", "oben", "an"))):
                melde("Wirkung nur unterhalb des Blickfelds" if nach["unten"] != vor["unten"] else "Keine sichtbare Wirkung",
                      kurz)  # fmt: skip
            if nach["leisten"] > vor["leisten"]:
                _leer_abschicken(page, leisten, ereignisse, anfragen, melde, kurz, warte_ms)
    finally:
        for art, f in hoerer.items():
            page.remove_listener(art, f)
    return befunde, geklickt, uebersprungen


def _leer_abschicken(page, leisten, ereignisse, anfragen, melde, kurz, warte_ms) -> None:
    form = page.locator(f":is({leisten}) form:visible").first
    if not form.count() or not form.evaluate("f => f.checkValidity()"):
        return
    ziel = form.locator("button[type=submit], button:not([type])")
    if not ziel.count():
        return
    ereignisse.clear()
    anfragen.clear()
    ziel.first.click()
    page.wait_for_timeout(warte_ms)
    if not anfragen and not page.locator(f":is({leisten}) :is([role=alert], .error):visible").count():
        melde("Leer abgeschickt: keine Meldung, keine Anfrage", kurz)
    for e in ereignisse:
        if e.startswith(("HTTP 5", "JS")):
            melde(f"Leer abgeschickt: {e[:140]}", kurz)


# Wahlprobe: bewirkt jede Wahl etwas? (Fassung 55, Vorschlag Gschafft 21.12.2026: „Balken“ zeigte bei zwei Kacheln
# dasselbe wie „Liste“; durchklicken() sah es nicht, weil der Knopf selbst ja wirkt.) Ändert nichts Gespeichertes,
# solange die Wahl nur die Ansicht betrifft; Wahlen in Leisten („Übernehmen“) prüft jede App selbst.
WAHL_KNOEPFE = "button[aria-pressed]:visible, [role=radio]:visible"
WAHL_NIE = re.compile(r"sortier", re.I)  # bei wenigen Daten kann die Reihenfolge zufällig gleich sein
_WAHL_ANZAHL = re.compile(r"\((\d+)\)\s*$")  # Filter mit gleicher Anzahl: gleiches Ergebnis ist richtig
_WAHL_ZUSTAND = """() => {
  const m = document.querySelector('main') || document.body;
  return [...m.querySelectorAll('*')]
    .filter(e => !e.closest('[role=dialog], [data-hilfe-text], [data-wahl]') && e.checkVisibility())
    .map(e => e.tagName + '.' + (typeof e.className === 'string' ? e.className : '')
      + (e.style && e.style.width ? '~' + e.style.width : '') + (e.children.length ? '' : ':' + e.textContent.trim())
      // Werte von Feldern gehören dazu: eine Wahl darf ein Feld füllen (Fassung 56, Vorschlag Gschafft 21.12.)
      + (/^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName) ? '=' + (/^(checkbox|radio)$/.test(e.type) ? e.checked : e.value) : ''))
    .join('|');
}"""
_WAHL_TITEL = """e => { const l = e.querySelector(':scope > legend') || (e.labels && e.labels[0]);
  const by = e.getAttribute('aria-labelledby'), b = by && document.getElementById(by);
  // umschließendes label: nur sein eigener Text, nicht die Möglichkeiten des Felds darin
  const t = l && (l.contains(e) ? [...l.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ')
                                : l.innerText);
  return ((t && t.trim()) || e.getAttribute('aria-label') || (b && b.innerText) || '?').trim() }"""


def wahlprobe(page, laden, ort: str = "", ohne: str = "[role=dialog], form", warte_ms: int = 250) -> list:
    """Je Gruppe von Wahlknöpfen (`fieldset` oder `[role=radiogroup]` mit mindestens zwei `aria-pressed`- bzw.
    `role=radio`-Knöpfen) und je Auswahlfeld außerhalb von `ohne` jede Möglichkeit wählen und den sichtbaren Inhalt
    ohne die Gruppe festhalten. Wahlknöpfe: zwei mit gleichem Ergebnis sind ein Befund; Auswahlfelder: nur, wenn alle
    gleich aussehen (ihre Möglichkeiten zeigen in Demo-Daten auch mal zufällig dasselbe), ohne die Möglichkeit mit
    leerem Wert („Alle“ eines Filters) und ohne deaktivierte Möglichkeiten. Werte von Feldern zählen zum Inhalt (eine
    Wahl darf ein Feld füllen). Ausgenommen: Sortieren (`WAHL_NIE`), Gruppen und Felder mit `data-wahl-ziel` (wählen,
    *was* bearbeitet wird), alles in `ohne` (Vorgabe Dialoge und Formulare: Eingaben ändern ihren eigenen Wert, keine
    Ansicht; Fassung 56). Ergebnis: Befunde
    {regel: "wahl", kind: "Wahl ohne Wirkung", text}."""
    befunde: list = []

    def melde(text: str) -> None:
        befunde.append({"regel": "wahl", "kind": "Wahl ohne Wirkung", "text": f"{ort}: {text}" if ort else text})

    def warte() -> None:
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(warte_ms)

    def gruppen() -> list:
        out = []
        for g in page.locator("fieldset:visible, [role=radiogroup]:visible").all():
            if g.evaluate(f"(e, o) => !!e.closest(o)", ohne) or g.get_attribute("data-wahl-ziel") is not None:
                continue
            if g.locator(WAHL_KNOEPFE).count() >= 2 and not WAHL_NIE.search(titel := g.evaluate(_WAHL_TITEL)):
                out.append((g, " ".join(titel.split())[:40]))
        return out

    laden()
    for n in range(len(gruppen())):
        laden()
        alle = gruppen()
        if n >= len(alle):
            break
        g, titel = alle[n]
        g.evaluate("e => e.setAttribute('data-wahl', '')")
        ergebnisse = []
        for k in g.locator(WAHL_KNOEPFE).all()[:8]:
            name = _name(k)
            k.click()
            warte()
            ergebnisse.append((name, page.evaluate(_WAHL_ZUSTAND)))
        for i, (a, za) in enumerate(ergebnisse):
            for b, zb in ergebnisse[i + 1 :]:
                ca, cb = _WAHL_ANZAHL.search(a), _WAHL_ANZAHL.search(b)
                if za == zb and not (ca and cb and ca.group(1) == cb.group(1)):
                    melde(f"„{titel}“: „{a}“ und „{b}“ zeigen dasselbe")
    laden()
    for n in range(page.locator("select:visible").count()):
        laden()
        s = page.locator("select:visible").nth(n)
        if not s.count() or s.evaluate("(e, o) => !!e.closest(o)", ohne) or s.get_attribute("data-wahl-ziel") is not None:
            continue
        titel = " ".join(s.evaluate(_WAHL_TITEL).split())[:40]
        if WAHL_NIE.search(titel):
            continue
        s.evaluate("e => e.setAttribute('data-wahl', '')")
        ergebnisse = []
        werte = s.locator("option:not(:disabled)").evaluate_all("l => l.map(o => [o.value, o.textContent.trim()])")[:6]
        for wert, text in werte:
            s.select_option(wert)
            warte()
            ergebnisse.append((text, page.evaluate(_WAHL_ZUSTAND)))
        # „Alle“ (leerer Wert) eines Filters zählt nicht: liegen alle Daten im einzigen Wert, ist gleich richtig
        ergebnisse = [e for e, (wert, _) in zip(ergebnisse, werte) if wert != ""] if len(werte) > 1 else ergebnisse
        if len(ergebnisse) > 1 and len({z for _, z in ergebnisse}) == 1:
            melde(f"„{titel}“: alle {len(ergebnisse)} Möglichkeiten zeigen dasselbe")
    return befunde
