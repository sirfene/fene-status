"""Eine Version überall (E36): alle Stellen aus fene-app.json gleich, gleich der obersten im Changelog. Ob ein Release
fällig ist (kein „Unveröffentlicht“, Tag fehlt noch), entscheidet gemeinsam/release/release.py (E38).

fene-app.json: "versionen": [{"datei": "backend/pyproject.toml", "muster": "^version = \\"(.+)\\"$"}, …];
jedes Muster (mehrzeilig) muss mindestens einmal treffen, jeder Treffer zählt.
"""

from __future__ import annotations

import re
import unittest

import fene
from test_changelog import top_version

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def versions() -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for entry in fene.config()["versionen"]:
        found = re.findall(entry["muster"], fene.read(entry["datei"]), re.MULTILINE)
        if not found:
            raise AssertionError(f"{entry['datei']}: Muster {entry['muster']!r} trifft nicht")
        out[entry["datei"]] = set(found)
    return out


class VersionenTest(unittest.TestCase):
    def test_ueberall_dieselbe(self):
        found = versions()
        alle = set().union(*found.values())
        self.assertEqual(len(alle), 1, f"verschiedene Versionen: {found}")
        (v,) = alle
        self.assertRegex(v, SEMVER)
        cfg = fene.config()["changelog"]
        top = top_version(fene.read(cfg.get("datei", "CHANGELOG.md")))
        self.assertEqual(top, v, f"oberste Version im Changelog {top}, im Code {v}")


if __name__ == "__main__":
    unittest.main()
