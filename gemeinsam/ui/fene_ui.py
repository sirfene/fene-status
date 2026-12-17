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
