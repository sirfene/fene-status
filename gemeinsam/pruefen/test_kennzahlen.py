"""Vertrag der Kennzahlen (gemeinsam/kennzahlen.py, Fassung 33): Apps mit Werkzeug prüfen ihre echte Ausgabe in einem
eigenen Test (`kennzahlen_test` in fene-app.json); die Quelle (fene-app-admin) hält die Kopie im Backend gleich."""

from __future__ import annotations

import sys
import unittest

import fene

sys.path.insert(0, str(fene.GEMEINSAM))
import kennzahlen

GUT = {
    "version": "1.2.3",
    "accounts": 4,
    "db_mb": 11,
    "backup": None,
    "offsite": {"at": "2026-12-14T03:00:00Z", "ok": True, "dump_bytes": 1},
    "koeder": {"treffer": 0, "zuletzt": None, "art": None},
    "leistung": {"fenster_min": 60, "anfragen": 0, "p95_ms": 0, "fehler_5xx": 0},
    "eigenes": {"was": 1},
}


class KennzahlenTest(unittest.TestCase):
    def test_vertrag(self):
        self.assertEqual(kennzahlen.pruefen(GUT), [])
        self.assertEqual(kennzahlen.pruefen({"error": "ruht"}), [])
        schlecht = dict(GUT, accounts=True, leistung={"fenster_min": 60, "anfragen": "7", "fehler_5xx": 0})
        self.assertEqual(
            kennzahlen.pruefen(schlecht),
            ["accounts fehlt oder ist keine Zahl ≥ 0", "leistung.anfragen: falscher Typ", "leistung.p95_ms fehlt"],
        )
        self.assertEqual(kennzahlen.pruefen({"accounts": 1}), ["version fehlt"])

    def test_app_prueft_ihre_ausgabe(self):
        if (fene.ROOT / "tools" / "abgleich.py").exists():
            kopie = fene.ROOT / "backend" / "src" / "fene_admin" / "services" / "kennzahlen_vertrag.py"
            quelle = (fene.GEMEINSAM / "kennzahlen.py").read_text(encoding="utf-8")
            self.assertEqual(kopie.read_text(encoding="utf-8"), quelle, "Kopie im Backend weicht von der Quelle ab")
            js = fene.ROOT / "frontend" / "src" / "lib" / "ladezeit.js"
            self.assertEqual(js.read_text(encoding="utf-8"), (fene.GEMEINSAM / "ui" / "ladezeit.js").read_text(encoding="utf-8"),
                             "Kopie von ladezeit.js in der Oberfläche weicht ab")  # fmt: skip
            return
        cfg = fene.config()
        if cfg.get("werkzeug") is None:
            self.skipTest("ohne Werkzeug keine Kennzahlen (statische App)")
        rel = cfg.get("kennzahlen_test")
        self.assertTrue(rel, "fene-app.json: „kennzahlen_test“ fehlt (Test, der die echte Ausgabe prüft)")
        text = fene.read(rel)
        self.assertIn("kennzahlen", text, f"{rel} nutzt gemeinsam/kennzahlen.py nicht")
        self.assertIn("pruefen(", text, f"{rel} ruft kennzahlen.pruefen nicht auf")


if __name__ == "__main__":
    unittest.main()
