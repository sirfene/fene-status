"""Gegenprobe zu gemeinsam/db/leerlauf.py (Leerlauf, Fassung 28): Auswertung ohne Docker und ohne Datenbank.
Statt psql ein Befehl mit fester Ausgabe; messen tut die App selbst mit leerlauf.py gegen ihre laufende Demo."""

from __future__ import annotations

import importlib.util
import sys
import unittest

import fene

spec = importlib.util.spec_from_file_location("leerlauf", fene.GEMEINSAM / "db" / "leerlauf.py")
leerlauf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(leerlauf)


def stand(xact: int, schreiben: int, lesen: int, job: int) -> dict:
    out = f"db\t{xact}\t{schreiben}\t{lesen}\ntab\tjob\t{job}\ntab\tsetting\t0\n"
    return leerlauf.db_stand([sys.executable, "-c", f"import sys; sys.stdin.read(); print({out!r}, end='')"])


class Leerlauf(unittest.TestCase):
    def test_ruhig_ohne_befund(self):
        d = leerlauf.unterschied(stand(100, 10, 1000, 5), stand(110, 12, 3000, 6))
        self.assertEqual(d["xact"], 10)
        self.assertEqual(d["tabellen"]["job"], 1)
        self.assertEqual(leerlauf.befunde({"x-api-1": 0.4}, {"db": d}, minuten=2), [])

    def test_jede_sekunde_schreiben_ist_ein_befund(self):
        d = leerlauf.unterschied(stand(0, 0, 0, 0), stand(362, 240, 5000, 240))  # 2 Minuten
        found = leerlauf.befunde({}, {"db": d}, minuten=2)
        self.assertEqual(len(found), 2, found)
        self.assertIn("180 Transaktionen", found[0])
        self.assertIn("geschrieben: job 240", found[1])

    def test_cpu_und_werkzeug(self):
        found = leerlauf.befunde({"gs-demo-api-1": 2.6, "gs-demo-worker-1": 0.1}, {}, minuten=3, werkzeug=1.5)
        self.assertEqual(len(found), 2, found)
        self.assertTrue(found[0].startswith("Werkzeug: im Mittel 1.5 %"))
        self.assertIn("gs-demo-api-1", found[1])

    def test_ohne_statistik_abbruch(self):
        with self.assertRaises(RuntimeError):
            leerlauf.db_stand([sys.executable, "-c", "import sys; sys.stdin.read()"])


if __name__ == "__main__":
    unittest.main()
