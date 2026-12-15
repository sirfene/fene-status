"""Vertrag der Kennzahlen (`<werkzeug> kennzahlen`, docs/ausfuehrer-schnittstelle.md), Fassung 33.

Eine Quelle für beide Seiten: Jede App prüft ihre echte Ausgabe in einem eigenen Test (`pruefen(out) == []`,
Angabe `kennzahlen_test` in fene-app.json), die App-Administration prüft jede gemeldete Ausgabe und zeigt
Abweichungen als Befund. So fällt ein umbenanntes Feld vor dem Release auf, nicht erst im Betrieb.

Pflicht sind `version` und `accounts`; die übrigen bekannten Felder dürfen fehlen oder `null` sein, aber wenn es
sie gibt, haben sie diese Form. Eigene Felder einer App sind erlaubt (Werte nur Zahlen und Zustände, nie Namen).
Nur Standardbibliothek, ab Python 3.9. Die App-Administration hält eine Kopie in ihrem Backend
(`services/kennzahlen_vertrag.py`), die `gemeinsam/pruefen/test_kennzahlen.py` gleich hält.
"""

from __future__ import annotations

import re
from typing import Any

ZAHL = (int, float)
TEXT = (str,)
OPT_TEXT = (str, type(None))
OPT_ZAHL = (int, float, type(None))

# Feld → Pflichtfelder darin mit erlaubten Typen (bool zählt nicht als Zahl)
BLOECKE: dict[str, dict[str, tuple]] = {
    "backup": {"at": TEXT, "mb": ZAHL, "count": (int,)},
    "offsite": {"at": OPT_TEXT, "ok": (bool,)},
    "restore": {"at": OPT_TEXT, "ok": (bool,)},
    "mail_problems": {"open": (int,), "at": OPT_TEXT},
    "uploads": {"used_mb": ZAHL, "limit_mb": ZAHL, "percent": ZAHL},
    "koeder": {"treffer": (int,), "zuletzt": OPT_TEXT, "art": OPT_TEXT},
    "leistung": {
        "fenster_min": (int,),
        "anfragen": (int,),
        "p95_ms": OPT_ZAHL,
        "fehler_5xx": (int,),
    },
    "ladezeit": {
        "fenster_min": (int,),
        "seiten": (int,),
        "lcp_p75_ms": OPT_ZAHL,
        "inp_p75_ms": OPT_ZAHL,
        "cls_p75": OPT_ZAHL,
    },
}
EINFACH: dict[str, tuple] = {
    "db_mb": OPT_ZAHL,
    "certificate_until": OPT_TEXT,
    "certificate_days": OPT_ZAHL,
}


# Freiwillige Teile eines Blocks: nur geprüft, wenn vorhanden. `koeder.adresse_hash`: die ersten 32 Zeichen (hex) von
# SHA-256 der kleingeschriebenen Köder-Adresse der Instanz (E57) – die Verwaltung legt daraus den Köder selbst an
FREIWILLIG: dict[str, dict[str, Any]] = {
    "koeder": {"adresse_hash": re.compile(r"[0-9a-f]{32}")},
}


def _passt(wert: Any, typen: tuple) -> bool:
    if isinstance(wert, bool) and bool not in typen:
        return False
    return isinstance(wert, typen)


def pruefen(out: Any) -> list[str]:
    """Abweichungen vom Vertrag, leer = in Ordnung. `{"error": …}` (nicht abrufbar) ist kein Verstoß."""
    if not isinstance(out, dict):
        return ["keine Kennzahlen (kein Objekt)"]
    if "error" in out:
        return []
    fehler = []
    if not isinstance(out.get("version"), str) or not out.get("version"):
        fehler.append("version fehlt")
    if not _passt(out.get("accounts"), (int,)) or out.get("accounts", -1) < 0:
        fehler.append("accounts fehlt oder ist keine Zahl ≥ 0")
    for feld, typen in EINFACH.items():
        if feld in out and not _passt(out[feld], typen):
            fehler.append(f"{feld}: falscher Typ")
    for feld, teile in BLOECKE.items():
        block = out.get(feld)
        if block is None:
            continue
        if not isinstance(block, dict):
            fehler.append(f"{feld}: kein Objekt")
            continue
        for teil, typen in teile.items():
            if teil not in block:
                fehler.append(f"{feld}.{teil} fehlt")
            elif not _passt(block[teil], typen):
                fehler.append(f"{feld}.{teil}: falscher Typ")
        for teil, muster in FREIWILLIG.get(feld, {}).items():
            if teil in block and not (
                isinstance(block[teil], str) and muster.fullmatch(block[teil])
            ):
                fehler.append(f"{feld}.{teil}: falsches Format")
    return fehler
