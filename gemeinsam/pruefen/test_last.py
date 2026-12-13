"""Gegenprobe zu gemeinsam/db/last.sh (Datenbank-Last, Fassung 15): zählt nur Zeilen in BEFUND-Abschnitten.
Statt psql ein Befehl, der eine feste Ausgabe liefert; die Datenbank selbst prüft die App mit last.sh."""

from __future__ import annotations

import subprocess
import unittest

import fene

LEER = """== Statistik seit
 seit
------
 Start der Datenbank

== BEFUND Fremdschlüssel ohne Index
 tabelle | fremdschluessel
---------+-----------------

== Hinweis: meist geschriebene Tabellen
 tabelle | zeilen
---------+--------
 job     |   6714
"""
BEFUND = LEER.replace("---------+-----------------\n", "---------+-----------------\n job     | fk_job_x\n")


def lauf(ausgabe: str) -> subprocess.CompletedProcess:
    script = fene.GEMEINSAM / "db" / "last.sh"
    return subprocess.run(["sh", str(script), "sh", "-c", 'cat >/dev/null; printf "%s" "$0"', ausgabe],
                          capture_output=True, text=True, check=False)  # fmt: skip


class LastTest(unittest.TestCase):
    def test_hinweise_sind_kein_befund(self):
        r = lauf(LEER)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 Befunde", r.stdout)

    def test_befund(self):
        r = lauf(BEFUND)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("1 Befund(e)", r.stdout)

    def test_psql_scheitert(self):
        r = subprocess.run(["sh", str(fene.GEMEINSAM / "db" / "last.sh"), "false"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
