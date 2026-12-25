"""Schutz vor JSON-Bomben (gemeinsam/schutz.py, Fassung 57): Verhalten der Middleware und Kopie im Backend der App."""

from __future__ import annotations

import asyncio
import json
import sys
import unittest

import fene

sys.path.insert(0, str(fene.GEMEINSAM))
import schutz


def anfrage(body: bytes, *, art: bytes | None = b"application/json", laenge: bool = True, method: str = "POST",
            path: str = "/api/v1/auth/anmelden", stuecke: int = 1, grenze: int = 1000, ausnahmen=()):  # noqa: ANN001
    """→ (Status, Körper der Antwort, was die App gelesen hat oder None)."""
    gelesen: list[bytes] = []
    gesendet: list[dict] = []

    async def app(scope, receive, send):  # noqa: ANN001
        while True:
            m = await receive()
            gelesen.append(m.get("body", b""))
            if not m.get("more_body"):
                break
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    headers = []
    if art is not None:
        headers.append((b"content-type", art))
    if laenge:
        headers.append((b"content-length", str(len(body)).encode()))
    n = max(1, len(body) // stuecke + 1)
    teile = [body[i:i + n] for i in range(0, len(body), n)] or [b""]
    nachrichten = [{"type": "http.request", "body": t, "more_body": i < len(teile) - 1} for i, t in enumerate(teile)]

    async def receive():
        return nachrichten.pop(0) if nachrichten else {"type": "http.disconnect"}

    async def send(m):  # noqa: ANN001
        gesendet.append(m)

    scope = {"type": "http", "method": method, "path": path, "headers": headers}
    asyncio.run(schutz.JsonSchutz(app, grenze=grenze, ausnahmen=ausnahmen)(scope, receive, send))
    status = next(m["status"] for m in gesendet if m["type"] == "http.response.start")
    antwort = b"".join(m.get("body", b"") for m in gesendet if m["type"] == "http.response.body")
    return status, antwort, (b"".join(gelesen) if gelesen else None)


class SchutzTest(unittest.TestCase):
    def test_gueltiges_json_kommt_unveraendert_an(self):
        body = json.dumps({"email": "a@b.de", "name": "Jürgen 😀", "x": "\\u0000 als Text"}).encode()
        self.assertEqual(anfrage(body, stuecke=3), (200, b"ok", body))
        self.assertEqual(anfrage(b"", laenge=False), (200, b"ok", b""))

    def test_zu_gross(self):
        bombe = b'{"email":[' + b",".join([b"{}"] * 600) + b"]}"
        status, antwort, gelesen = anfrage(bombe)
        self.assertEqual((status, gelesen), (413, None))
        self.assertIn("zu groß", json.loads(antwort)["detail"])
        self.assertEqual(anfrage(bombe, laenge=False, stuecke=10)[::2], (413, None))  # ohne Länge: mitgezählt
        self.assertEqual(anfrage(bombe, art=None)[::2], (413, None))  # ohne Content-Type liest FastAPI auch JSON

    def test_unlesbare_zeichen(self):
        for body in (b'{"email":"\\ud800"}', b'{"\\udfff":1}', b'{"email":"a\\u0000b"}', b'["\xed\xa0\x80"]'):
            with self.subTest(body=body):
                self.assertEqual(anfrage(body)[::2], (400, None))
        self.assertEqual(anfrage(b'{"e":"\\ud83d\\ude00"}')[0], 200)  # Paar = Emoji

    def test_anderes_laeuft_durch(self):
        gross = b"x" * 5000
        self.assertEqual(anfrage(gross, art=b"multipart/form-data; boundary=x")[0], 200)
        self.assertEqual(anfrage(gross, art=b"image/png")[0], 200)
        self.assertEqual(anfrage(gross, method="GET")[0], 200)
        self.assertEqual(anfrage(gross, path="/api/v1/eingang/brevo", ausnahmen=("/api/v1/eingang/",))[0], 200)
        self.assertEqual(anfrage(b"[" * 450 + b"]" * 40)[0], 200)  # kein gültiges JSON: meldet FastAPI

    def test_fehler_ohne_eingabe(self):
        fehler = [{"type": "string_type", "loc": ("body", "email"), "msg": "Input should be a valid string",
                   "input": [{}] * 1000, "ctx": {"x": 1}}, {"type": "x", "loc": ("body", "\ud800"), "msg": "m"}]  # fmt: skip
        aus = schutz.fehler_422(fehler * 30)
        self.assertEqual(len(aus), 20)
        self.assertEqual(aus[0], {"type": "string_type", "loc": ["body", "email"], "msg": "Input should be a valid string"})
        json.dumps(aus, ensure_ascii=False).encode("utf-8")  # kein einzelnes Surrogat mehr

    def test_kopie_in_der_app(self):
        cfg = fene.config()
        if (fene.ROOT / "tools" / "abgleich.py").exists():
            rel = "backend/src/fene_admin/schutz.py"
        elif cfg.get("werkzeug") is None:
            self.skipTest("statische App ohne API")
        else:
            rel = cfg.get("schutz")
            self.assertTrue(rel, "fene-app.json: „schutz“ fehlt (Kopie von gemeinsam/schutz.py im Backend)")
        quelle = (fene.GEMEINSAM / "schutz.py").read_text(encoding="utf-8")
        self.assertEqual(fene.read(rel), quelle, f"{rel} weicht von gemeinsam/schutz.py ab")
        paket = (fene.ROOT / rel).parent
        nutzt = [p for p in paket.rglob("*.py") if p.name != "schutz.py"
                 and "JsonSchutz" in (t := p.read_text(encoding="utf-8")) and "fehler_422" in t]  # fmt: skip
        self.assertTrue(nutzt, f"keine Datei in {paket.relative_to(fene.ROOT)} bindet JsonSchutz und fehler_422 ein")


if __name__ == "__main__":
    unittest.main()
