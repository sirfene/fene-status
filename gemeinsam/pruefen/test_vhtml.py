"""Jedes v-html begründet (Fassung 25, Durchsicht – gemeinsam/DURCHSICHT.md).

v-html setzt HTML ungeprüft in die Seite; mit Text von Nutzern ist das Einschleusen von Skript (XSS). Erlaubt nur für
eigene, feste Texte oder vorher bereinigtes HTML – und dann mit Begründung höchstens fünf Zeilen davor:
    <!-- eslint-disable-next-line vue/no-v-html -- feste Texte aus lib/hilfe.ts -->
Nur Standardbibliothek; ohne git (Paket ohne Repo) übersprungen.
"""

from __future__ import annotations

import re
import shutil
import unittest

import fene

REASON = re.compile(r"vue/no-v-html\s+--\s*\S")
LOOKBACK = 5


def unexplained() -> list[str]:
    out = []
    for rel in filter(None, fene.git("ls-files", "*.vue").stdout.split("\n")):
        path = fene.ROOT / rel
        if "node_modules/" in rel or not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
        for i, line in enumerate(lines):
            if re.search(r"(^|\s)v-html\s*=", line) and not any(
                REASON.search(prev) for prev in lines[max(0, i - LOOKBACK) : i + 1]
            ):
                out.append(f"{rel}:{i + 1}")
    return out


class VHtml(unittest.TestCase):
    def setUp(self) -> None:
        if not shutil.which("git") or fene.git("rev-parse", "--git-dir").returncode != 0:
            self.skipTest("ohne git")

    def test_every_vhtml_has_reason(self) -> None:
        missing = unexplained()
        self.assertEqual(
            missing,
            [],
            "v-html ohne Begründung – davor <!-- eslint-disable-next-line vue/no-v-html -- <Grund> --> "
            "(nur feste oder bereinigte Texte, nie Eingaben von Nutzern)",
        )


if __name__ == "__main__":
    unittest.main()
