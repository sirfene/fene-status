"""Schutz vor JSON-Bomben und unlesbaren Zeichen (Fassung 57, docs/angriffe.md der App-Administration, Runde 4).

FastAPI liest den Körper einer Anfrage ganz in Python-Objekte, bevor es ihn prüft, und schickt bei 422 die ganze
Eingabe zurück. Eine Liste aus Millionen `{}` an die Anmeldung (ohne Konto, 5 MB) brachte so jede App über ihre
Speichergrenze. Ein Text mit `\\ud800` oder `\\u0000` gab 500 statt 400 und damit falschen Alarm im Wächter.

Jede App hält eine wörtliche Kopie im Backend (Pfad `schutz` in fene-app.json; `gemeinsam/pruefen/test_schutz.py`
hält sie gleich) und bindet beides ein:

    from <paket>.schutz import JsonSchutz, fehler_422
    app.add_middleware(JsonSchutz, grenze=1_000_000, ausnahmen=("/api/v1/eingang/",))

    @app.exception_handler(RequestValidationError)
    async def _ungueltig(request, exc):
        return JSONResponse({"detail": fehler_422(exc.errors())}, status_code=422)

`JsonSchutz` gilt für Anfragen mit JSON-Körper (Content-Type mit „json“ oder ohne Content-Type – FastAPI liest dann
auch JSON). Über `grenze` Bytes: 413, ohne den Rest zu lesen. Darunter: Text mit einzelnen Surrogaten oder dem
Nullzeichen gibt 400. Uploads (multipart, Bilder, PDF) laufen unverändert durch, sie begrenzt der Caddy und die App.
`ausnahmen`: Pfadanfänge, die ihren Körper selbst lesen und begrenzen (z. B. ein Webhook mit Token).

Nur Standardbibliothek, ab Python 3.9.
"""

from __future__ import annotations

import json
from typing import Any

SCHREIBEND = {"POST", "PUT", "PATCH", "DELETE"}
HOECHSTENS_FEHLER = 20


def _ist_json(headers: list[tuple[bytes, bytes]]) -> tuple[bool, int | None]:
    art, laenge = None, None
    for k, v in headers:
        if k == b"content-type":
            art = v.lower()
        elif k == b"content-length":
            try:
                laenge = int(v)
            except ValueError:
                laenge = -1
    return art is None or b"json" in art, laenge


def _zeichen_ok(daten: Any) -> bool:
    """Kein Nullzeichen, keine einzelnen Surrogate (gehen weder in PostgreSQL noch in UTF-8)."""
    offen = [daten]
    while offen:
        w = offen.pop()
        if isinstance(w, dict):
            offen.extend(w.keys())
            offen.extend(w.values())
        elif isinstance(w, list):
            offen.extend(w)
        elif isinstance(w, str):
            if "\x00" in w:
                return False
            try:
                w.encode("utf-8")
            except UnicodeEncodeError:
                return False
    return True


async def _antwort(send, status: int, text: str) -> None:
    body = json.dumps({"detail": text}, ensure_ascii=False).encode("utf-8")
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                            (b"connection", b"close")]})  # fmt: skip
    await send({"type": "http.response.body", "body": body})


class JsonSchutz:
    """ASGI-Middleware: JSON-Körper höchstens `grenze` Bytes und nur mit lesbaren Zeichen."""

    def __init__(self, app, grenze: int = 1_000_000, ausnahmen: tuple[str, ...] = ()) -> None:
        self.app, self.grenze, self.ausnahmen = app, grenze, tuple(ausnahmen)

    async def __call__(self, scope, receive, send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] not in SCHREIBEND
            or scope["path"].startswith(self.ausnahmen)
        ):
            await self.app(scope, receive, send)
            return
        json_art, laenge = _ist_json(scope.get("headers") or [])
        if not json_art:
            await self.app(scope, receive, send)
            return
        if laenge is not None and laenge > self.grenze:
            await _antwort(send, 413, "Anfrage zu groß.")
            return
        teile, gelesen = [], 0
        while True:
            m = await receive()
            if m["type"] != "http.request":  # Verbindung weg
                return
            stueck = m.get("body", b"")
            gelesen += len(stueck)
            if gelesen > self.grenze:
                await _antwort(send, 413, "Anfrage zu groß.")
                return
            teile.append(stueck)
            if not m.get("more_body"):
                break
        body = b"".join(teile)
        if body:
            try:
                daten = json.loads(body)
            except ValueError:
                daten = None  # kein gültiges JSON: das meldet FastAPI selbst (400/422)
            except RecursionError:
                daten = None
            else:
                if not _zeichen_ok(daten):
                    await _antwort(send, 400, "Die Anfrage enthält ungültige Zeichen.")
                    return
            del daten
        geliefert = False

        async def nochmal():
            nonlocal geliefert
            if geliefert:
                return await receive()
            geliefert = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, nochmal, send)


def _lesbar(wert: Any) -> Any:
    if isinstance(wert, str):
        return wert.encode("utf-8", "replace").decode("utf-8")[:200]
    if isinstance(wert, (int, float)) and not isinstance(wert, bool):
        return wert
    return _lesbar(str(wert))


def fehler_422(fehler: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Antwort bei ungültigen Angaben ohne die Eingabe selbst (`input`, `ctx`): höchstens 20, nur Art, Ort, Text."""
    return [
        {"type": _lesbar(f.get("type", "")), "loc": [_lesbar(x) for x in f.get("loc", ())][:10],
         "msg": _lesbar(f.get("msg", ""))}
        for f in fehler[:HOECHSTENS_FEHLER]
    ]  # fmt: skip
