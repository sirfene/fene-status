"""Stand- und Vorschlagsdatei bleiben kurz (Fassung 40): unter „Zuletzt erledigt“ in docs/stand-app-administration.md
nur das Neueste, in docs/vorschlaege-app-administration.md nur offene und wenige entschiedene Einträge. Ältere
Einträge löschen: die Entscheidungen stehen in AUFGABEN.md bzw. im Archiv der App-Administration, der Verlauf in git
und im Changelog."""

from __future__ import annotations

import re
import unittest

import fene

ERLEDIGT_ZEILEN = 40
ENTSCHIEDEN = 5


class StandTest(unittest.TestCase):
    def test_zuletzt_erledigt_kurz(self):
        path = fene.ROOT / "docs" / "stand-app-administration.md"
        if not path.exists():
            self.skipTest("keine Stand-Datei (Quelle)")
        part = re.split(r"^## Zuletzt erledigt[^\n]*\n", path.read_text(encoding="utf-8"), maxsplit=1,
                        flags=re.MULTILINE)  # fmt: skip
        lines = re.split(r"^## ", part[1], maxsplit=1, flags=re.MULTILINE)[0].strip().splitlines() if len(part) == 2 else []
        self.assertLessEqual(len(lines), ERLEDIGT_ZEILEN,
                             f"„Zuletzt erledigt“ hat {len(lines)} Zeilen (höchstens {ERLEDIGT_ZEILEN}): nur die "
                             "letzten Fassungen behalten, Älteres löschen (steht in git und im Changelog)")  # fmt: skip

    def test_wenige_entschiedene_vorschlaege(self):
        path = fene.ROOT / "docs" / "vorschlaege-app-administration.md"
        if not path.exists():
            self.skipTest("keine Vorschlagsdatei")
        stands = re.findall(r"^Stand:\s*(\S+)", path.read_text(encoding="utf-8"), re.MULTILINE)
        done = [s for s in stands if s.lower() != "offen"]
        self.assertLessEqual(len(done), ENTSCHIEDEN,
                             f"{len(done)} entschiedene Vorschläge (höchstens {ENTSCHIEDEN}): ältere löschen, die "
                             "Entscheidung steht in AUFGABEN.md bzw. im Archiv der App-Administration")  # fmt: skip


if __name__ == "__main__":
    unittest.main()
