"""Erinnerung ans große UI-Review (gemeinsam/ui/ui_zaehler.py, Fassung 31): zählt nur Releases nach dem Stand, deren
Oberfläche sich geändert hat, Versionsdateien nicht; ohne bekannten Stand schweigt sie."""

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


if __name__ == "__main__":
    unittest.main()
