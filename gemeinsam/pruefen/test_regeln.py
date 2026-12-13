"""Gegenprobe zu gemeinsam/regeln.py (Fassung 13, E46): „Gemeinsame Regeln“ wörtlich in AGENTS.md übernehmen."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("regeln", Path(__file__).resolve().parent.parent / "regeln.py")
assert _spec and _spec.loader
regeln = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(regeln)


def _rules(fassung: str, *zeilen: str) -> str:
    return (
        "# Grundregeln\n\nVermerk „Quelle: …, Fassung " + fassung + "“.\n\n## Gemeinsame Regeln\n"
        + "\n".join(zeilen) + "\n\n## Statische Apps (E45)\n- statisch\n\n## Neue App anlegen\n- x\n"
    )


ALT = (
    "# AGENTS.md\n\n## Gemeinsame Regeln\nQuelle: fene-app-admin `docs/app-grundregeln.md`, Fassung 2.7 (12.12.2026).\n"
    "Wörtlich übernommen.\n\n1. Regel eins\n\n## Statische Apps (E45)\n- statisch\n\n## Eigene Regeln\n- bleibt\n"
)


class Regeln(unittest.TestCase):
    def test_erste_uebernahme_setzt_marken(self) -> None:
        neu = regeln.uebernehmen(_rules("2.8 (13.12.2026)", "1. Regel eins", "2. Regel zwei"), ALT)
        self.assertIn("Fassung 2.8 (13.12.2026)", neu)
        self.assertIn("2. Regel zwei", neu)
        self.assertIn(regeln.ANFANG, neu)
        self.assertIn(regeln.ENDE, neu)
        self.assertEqual(neu.count("- statisch"), 1)
        self.assertTrue(neu.rstrip().endswith("## Eigene Regeln\n- bleibt"))

    def test_mit_marken_wiederholbar(self) -> None:
        r = _rules("2.9 (14.12.2026)", "1. Regel eins neu")
        einmal = regeln.uebernehmen(r, regeln.uebernehmen(_rules("2.8 (13.12.2026)", "1. Regel eins"), ALT))
        self.assertIn("1. Regel eins neu", einmal)
        self.assertNotIn("\n1. Regel eins\n", einmal)
        self.assertEqual(regeln.uebernehmen(r, einmal), einmal)

    def test_ohne_vermerk_fehler(self) -> None:
        with self.assertRaises(ValueError):
            regeln.uebernehmen(_rules("2.8 (13.12.2026)", "1. x"), "# AGENTS.md\n- nichts\n")


if __name__ == "__main__":
    unittest.main()
