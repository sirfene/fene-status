"""Hilfen der Oberflächen-Prüfung aller Fene-Apps mit Playwright (E36), Teil von gemeinsam/.

    import sys; sys.path.insert(0, "<Pfad zu gemeinsam/ui>")
    import fene_ui
    fene_ui.foto(page, "shots/start.png", touch)   # statt page.screenshot(…)
    befunde = fene_ui.regeln(page, {"handy": …, "touch": touch, …})

Warum foto(): Chromium verliert bei page.screenshot(full_page=True) die Touch-Nachbildung des Kontexts (danach
navigator.maxTouchPoints 0 und pointer: fine, bis die Seite geschlossen wird; Playwright 1.46 und 1.49, Vorschlag
Gschafft 10.12.2026). Jede weitere Seite würde ohne Touch geprüft. foto() schaltet sie danach wieder ein.
"""

from __future__ import annotations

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
