"""fene-app.json vollständig und gemeinsam/ unverändert (E36)."""

from __future__ import annotations

import unittest

import fene


class AngabenTest(unittest.TestCase):
    def test_pflichtangaben(self):
        cfg = fene.config()
        for key, kind in fene.REQUIRED.items():
            self.assertIn(key, cfg, f"fene-app.json: „{key}“ fehlt")
            self.assertIsInstance(cfg[key], kind, f"fene-app.json: „{key}“ hat den falschen Typ")
        self.assertTrue(cfg["changelog"].get("bereiche"), "fene-app.json: changelog.bereiche fehlt")
        self.assertTrue(cfg["versionen"], "fene-app.json: versionen ist leer")
        for key in ("pruefung", "release"):
            self.assertIn(key, cfg["ci"], f"fene-app.json: ci.{key} fehlt")

    def test_fassung_lesbar(self):
        text = (fene.GEMEINSAM / "FASSUNG").read_text(encoding="utf-8").strip()
        self.assertRegex(text, r"^\d+ \(\d{2}\.\d{2}\.\d{4}\)$")


if __name__ == "__main__":
    unittest.main()
