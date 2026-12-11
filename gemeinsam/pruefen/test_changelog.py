"""Changelog nach Grundregel (E36): Versionen, Bereiche, Art jedes Punkts.

Format: „## [x.y.z] – JJJJ-MM-TT“, darunter „### <Bereich>“ (nur die Bereiche aus fene-app.json, je Version
höchstens einmal), darunter Punkte „- **Neu:** …“, „- **Geändert:** …“ oder „- **Behoben:** …“ (Folgezeilen
eingerückt). Neueste Version oben, Versionen streng fallend, Daten nicht steigend. Vorbild: Gschafft tools/test_changelog.py.
Ganz oben darf „## [Unveröffentlicht]“ stehen (Vorschlag Pultnachbar 10.12.2026): fertige Änderungen bis zum Release,
gleiche Regeln für Bereiche und Punkte; beim Release in „## [x.y.z] – Datum“ umbenennen (beim Tag ein Befund).
"""

from __future__ import annotations

import datetime
import re
import unittest

import fene

HEAD = re.compile(r"^## \[(\d+)\.(\d+)\.(\d+)\] – (\d{4}-\d{2}-\d{2})$")
UNRELEASED = "## [Unveröffentlicht]"
KINDS = ("- **Neu:** ", "- **Geändert:** ", "- **Behoben:** ")
DATE_END = re.compile(r"\d{4}-\d{2}-\d{2}\s*$")


def check(text: str, areas: list[str]) -> list[str]:
    found: list[str] = []
    last_v = last_d = None
    current = None
    seen: set[str] = set()
    area = None
    bullets = 0

    def close() -> None:
        if current and not seen:
            found.append(f"{current}: kein Bereich")
        if area and not bullets:
            found.append(f"{current}: Bereich {area!r} ohne Punkt")

    for no, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            close()
            if line.rstrip() == UNRELEASED:
                if current is not None:
                    found.append(f"Zeile {no}: [Unveröffentlicht] nur ganz oben")
                current, seen, area, bullets = line, set(), None, 0
                continue
            m = HEAD.match(line)
            if not m:
                found.append(f"Zeile {no}: Versionsüberschrift falsch: {line!r}")
                current, seen, area, bullets = line, set(), None, 0
                continue
            v = tuple(int(x) for x in m.group(1, 2, 3))
            try:
                d = datetime.date.fromisoformat(m.group(4))
            except ValueError:
                found.append(f"Zeile {no}: kein gültiges Datum: {line!r}")
                d = last_d
            if last_v is not None and v >= last_v:
                found.append(
                    f"Zeile {no}: Version {m.group(1)}.{m.group(2)}.{m.group(3)} nicht kleiner als die darüber"
                )
            if last_d is not None and d is not None and d > last_d:
                found.append(f"Zeile {no}: Datum jünger als bei der Version darüber")
            last_v, last_d = v, d
            current, seen, area, bullets = line, set(), None, 0
        elif line.startswith("### "):
            if area and not bullets:
                found.append(f"Zeile {no}: Bereich {area!r} davor ohne Punkt")
            area, bullets = line[4:].strip(), 0
            if current is None:
                found.append(f"Zeile {no}: Bereich vor der ersten Version")
            if area not in areas:
                found.append(f"Zeile {no}: Bereich {area!r} nicht in {areas}")
            if area in seen:
                found.append(f"Zeile {no}: Bereich {area!r} doppelt in {current}")
            seen.add(area)
        elif line.startswith("- "):
            if current is None or area is None:
                found.append(f"Zeile {no}: Punkt ohne Version oder Bereich")
            if not line.startswith(KINDS):
                found.append(f"Zeile {no}: Punkt beginnt nicht mit **Neu:**, **Geändert:** oder **Behoben:**")
            bullets += 1
        elif (
            area is not None and line.strip() and not line.startswith("  ")
        ):  # Einleitung vor dem ersten Bereich erlaubt
            found.append(f"Zeile {no}: Text außerhalb eines Punkts: {line[:60]!r}")
        if current is not None and DATE_END.search(line) and not line.startswith("## "):
            found.append(f"Zeile {no}: endet auf ein Datum ohne „## [“ (verlorene Überschrift?)")
    close()
    if last_v is None:
        found.append("keine Version gefunden")
    return found


def has_unreleased(text: str) -> bool:
    return any(line.rstrip() == UNRELEASED for line in text.splitlines())


def top_version(text: str) -> str | None:
    """Oberste veröffentlichte Version (ein Abschnitt [Unveröffentlicht] darüber zählt nicht)."""
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            return ".".join(m.group(1, 2, 3))
    return None


class ChangelogTest(unittest.TestCase):
    def test_changelog(self):
        cfg = fene.config()["changelog"]
        found = check(fene.read(cfg.get("datei", "CHANGELOG.md")), cfg["bereiche"])
        self.assertEqual(found, [], "\n".join(found[:20]))

    # Gegenproben: der Test erkennt, wofür es ihn gibt
    GOOD = "# Changelog\n\n## [1.1.0] – 2026-12-10\n\n### A\n- **Neu:** x\n  weiter\n\n## [1.0.0] – 2026-12-09\n\n### B\n- **Behoben:** y\n"

    def test_gegenprobe_gut(self):
        self.assertEqual(check(self.GOOD, ["A", "B"]), [])
        top = "# C\n\n## [Unveröffentlicht]\n\n### B\n- **Neu:** u\n\n" + self.GOOD.split("\n\n", 1)[1]
        self.assertEqual(check(top, ["A", "B"]), [])
        self.assertEqual(top_version(top), "1.1.0")
        self.assertTrue(has_unreleased(top))

    def test_gegenprobe_fehler(self):
        cases = {
            "verlorene Überschrift": self.GOOD.replace("## [1.0.0] – 2026-12-09", "[1.0.0] – 2026-12-09"),
            "fremder Bereich": self.GOOD.replace("### B", "### C"),
            "doppelter Bereich": self.GOOD.replace("  weiter\n", "\n### A\n- **Neu:** z\n"),
            "Reihenfolge": self.GOOD.replace("[1.0.0]", "[1.2.0]"),
            "Datum": self.GOOD.replace("2026-12-09", "2026-12-11"),
            "Art fehlt": self.GOOD.replace("- **Behoben:** y", "- y"),
            "Bereich leer": self.GOOD.replace("- **Behoben:** y\n", ""),
            "Überschrift": self.GOOD.replace("## [1.1.0] – 2026-12-10", "## 1.1.0"),
            "Unveröffentlicht nicht oben": self.GOOD.replace(
                "## [1.0.0]", "## [Unveröffentlicht]\n\n### A\n- **Neu:** u\n\n## [1.0.0]"
            ),
            "Unveröffentlicht ohne Art": "# C\n\n## [Unveröffentlicht]\n\n### A\n- u\n\n"
            + self.GOOD.split("\n\n", 1)[1],
        }
        for name, text in cases.items():
            self.assertNotEqual(check(text, ["A", "B"]), [], name)


if __name__ == "__main__":
    unittest.main()
