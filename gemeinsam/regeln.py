#!/usr/bin/env python3
"""„Gemeinsame Regeln“ aus den Grundregeln der App-Administration wörtlich in die AGENTS.md der App übernehmen
(Fassung 13, E46). Aufgerufen von gemeinsam/holen.sh mit dem veröffentlichten Stand der Grundregeln:
  python3 gemeinsam/regeln.py <app-grundregeln.md> <AGENTS.md>
Ersetzt den Block zwischen den Marken <!-- gemeinsame-regeln:anfang --> und <!-- gemeinsame-regeln:ende --> und den
Vermerk „Fassung x (Datum)“ davor. Fehlen die Marken (Übernahme vor Fassung 13), gilt als alter Block: ab der ersten
Zeile nach dem Absatz mit dem Vermerk bis vor die erste Überschrift „## …“, die es in den Grundregeln nicht gibt; die
Marken werden dabei gesetzt. Ändert sonst nichts. Ausgang 0 geändert oder schon aktuell, 1 Block nicht gefunden.
Nur Standardbibliothek.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ANFANG, ENDE = "<!-- gemeinsame-regeln:anfang -->", "<!-- gemeinsame-regeln:ende -->"
VERMERK = "Quelle: fene-app-admin `docs/app-grundregeln.md`"
FASSUNG = re.compile(r"Fassung [\d.]+ \([\d.]+\)")


def quelle(rules: str) -> tuple[str, list[str]]:
    """Fassung („2.7 (12.12.2026)“) und Zeilen des Abschnitts „Gemeinsame Regeln“ der Grundregeln."""
    m = FASSUNG.search(rules)
    if not m:
        raise ValueError("Grundregeln ohne Vermerk „Fassung x (Datum)“")
    part = rules.split("\n## Gemeinsame Regeln\n", 1)[1].split("\n## Neue App anlegen", 1)[0]
    return m.group(0), [line.rstrip() for line in part.strip("\n").splitlines()]


def uebernehmen(rules: str, agents: str) -> str:
    fassung, block = quelle(rules)
    lines = agents.splitlines()
    v = next((i for i, line in enumerate(lines) if line.startswith(VERMERK)), None)
    if v is None:
        raise ValueError(f"AGENTS.md ohne Vermerk „{VERMERK} …“")
    # Vermerk kann umbrochen sein: Fassung in der Zeile mit dem Vermerk oder der nächsten ersetzen
    for i in (v, v + 1):
        if i < len(lines) and FASSUNG.search(lines[i]):
            lines[i] = FASSUNG.sub(fassung, lines[i], count=1)
            break
    if ANFANG in lines and ENDE in lines:
        a, e = lines.index(ANFANG), lines.index(ENDE)
    else:
        a = v
        while a < len(lines) and lines[a].strip():  # Ende des Absatzes mit dem Vermerk
            a += 1
        while a < len(lines) and not lines[a].strip():
            a += 1
        eigene = {line for line in block if line.startswith("## ")}
        e = next((i for i in range(a, len(lines)) if lines[i].startswith("## ") and lines[i] not in eigene), len(lines))
        while e > a and not lines[e - 1].strip():
            e -= 1
        lines[a:e] = [ANFANG, *lines[a:e], ENDE]
        a, e = a, e + 1
    lines[a : e + 1] = [ANFANG, *block, ENDE]
    return "\n".join(lines) + "\n"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    rules = Path(sys.argv[1]).read_text(encoding="utf-8")
    path = Path(sys.argv[2])
    alt = path.read_text(encoding="utf-8")
    try:
        neu = uebernehmen(rules, alt)
    except ValueError as exc:
        print(f"regeln.py: {exc}", file=sys.stderr)
        return 1
    if neu != alt:
        path.write_text(neu, encoding="utf-8")
        print(f"AGENTS.md: Gemeinsame Regeln übernommen ({quelle(rules)[0]})")
    else:
        print("AGENTS.md: Gemeinsame Regeln aktuell")
    return 0


if __name__ == "__main__":
    sys.exit(main())
