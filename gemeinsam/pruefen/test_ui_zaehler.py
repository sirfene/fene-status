"""Erinnerung ans große UI-Review (gemeinsam/ui/ui_zaehler.py, Fassung 31, nach Umfang ab 45): zählt nur Releases
nach dem Stand, deren Oberfläche sich geändert hat, Versionsdateien und Tests nicht; fällig nach Umfang, Werkzeug
oder Zeit; ohne bekannten Stand schweigt sie."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import fene

sys.path.insert(0, str(fene.GEMEINSAM / "ui"))
import ui_zaehler


class UiZaehlerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "probe@example.invalid")
        self.git("config", "user.name", "Probe")
        self.old = ui_zaehler.ROOT
        ui_zaehler.ROOT = self.root

    def tearDown(self):
        ui_zaehler.ROOT = self.old
        self.tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def release(self, tag: str, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", tag)
        self.git("tag", tag)

    def test_zaehlt_nur_oberflaeche(self):
        self.release("v1.9.0", "frontend/a.vue", "1")
        self.release("v1.10.0", "frontend/a.vue", "2")
        self.release("v1.10.1", "backend/b.py", "x")
        self.release("v1.10.2", "frontend/package.json", "{}")
        self.release("v1.11.0", "frontend/a.vue", "3")
        alle = ui_zaehler.tags()
        self.assertEqual(alle, ["v1.9.0", "v1.10.0", "v1.10.1", "v1.10.2", "v1.11.0"])
        self.assertEqual(ui_zaehler.seit("v1.9.0", alle), ["v1.10.0", "v1.11.0"])
        self.assertEqual(ui_zaehler.seit("v1.10.0", alle), ["v1.11.0"])
        self.assertEqual(ui_zaehler.seit("v0.1.0", alle), [])

    def test_gruende_nach_umfang(self):
        (self.root / "fene-app.json").write_text('{"ui_gemeinsam": ["frontend/app.css"]}', encoding="utf-8")
        self.release("v1.0.0", "frontend/a.vue", "1")
        self.release("v1.0.1", "frontend/a.vue", "2")
        alle = ui_zaehler.tags()
        jetzt = 1e10  # weit nach dem Stand: Zeit allein wäre fällig
        self.assertEqual(ui_zaehler.gruende("v1.0.1", alle, jetzt), [])  # nichts seit dem Stand
        self.assertEqual(ui_zaehler.gruende("v1.0.0", alle, jetzt)[-1][-21:], "Tage seit dem letzten")
        self.assertEqual(ui_zaehler.gruende("v1.0.0", alle, 0), [])  # klein und frisch: nicht fällig
        self.release("v1.1.0", "frontend/app.css", "x\n" * 51)
        self.release("v1.2.0", "frontend/b.vue", "y\n" * 801)
        self.release("v1.2.1", "frontend/b.test.ts", "z\n" * 900)  # Tests zählen nie
        self.release("v1.3.0", "gemeinsam/werkzeuge.json", '{"playwright": "9.0.0"}')
        g = ui_zaehler.gruende("v1.0.0", ui_zaehler.tags(), 0)
        self.assertEqual(g[:2], ["gemeinsame Teile der Oberfläche: 51 Zeilen", "großer Umbau: 854 Zeilen"])
        self.assertEqual(ui_zaehler.seit("v1.2.0", ui_zaehler.tags()), [])
        for i in range(10):
            self.release(f"v2.{i}.0", "frontend/a.vue", str(i))
        self.assertIn("10 Releases mit Oberflächenänderung", ui_zaehler.gruende("v1.3.0", ui_zaehler.tags(), 0))


if __name__ == "__main__":
    unittest.main()
