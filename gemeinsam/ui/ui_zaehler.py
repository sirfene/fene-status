"""Erinnerung an das große UI-Review (Grundregeln „Oberflächen-Prüfung“, Fassung 31, nach Umfang ab Fassung 45).

Rechnet aus den Tags des Release-Ablaufs (E38) seit dem letzten großen Review (`tools/ui-review-stand`, eingecheckt,
ein Tag wie `v1.35.6`) bis zum neuesten Release. Fällig, sobald eins zutrifft:
- gemeinsame Teile der Oberfläche (`ui_gemeinsam` in fene-app.json: globale Stile, App-Gerüst, Navigation …) mehr
  als 50 Zeilen geändert;
- großer Umbau: mehr als 800 geänderte Zeilen in `ui_pfade` (Vorgabe `frontend/`);
- neues Playwright (`gemeinsam/werkzeuge.json`);
- Sicherheitsnetz: 10 Releases mit Oberflächenänderung, oder 60 Tage seit dem Stand und mindestens eins.
Versionsdateien (`package.json`, `package-lock.json`), Tests und erzeugte Typen (`*.test.ts`, `*.d.ts` …) zählen
nie. Läuft als SessionStart-Hook
(gemeinsam/claude-settings.json) und schweigt, solange nichts fällig ist oder der Stand fehlt. Ändert nichts außer
mit `--erledigt`.

  python3 gemeinsam/ui/ui_zaehler.py             Erinnerung mit Grund, wenn fällig
  python3 gemeinsam/ui/ui_zaehler.py --zeigen    Zahl und Releases immer zeigen
  python3 gemeinsam/ui/ui_zaehler.py --erledigt  nach dem Review: Stand auf das neueste Release (danach committen)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

FAELLIG = 10  # Releases mit Oberflächenänderung
TAGE = 60
GEMEINSAM_ZEILEN = 50
UMBAU_ZEILEN = 800
NIE = ("*.test.ts", "*.spec.ts", "*.test.js", "*.d.ts", "*.snap")  # Tests und erzeugte Typen
ROOT = Path(__file__).resolve().parent.parent.parent
STAND = ROOT / "tools" / "ui-review-stand"


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=30, check=False)


def tags() -> list[str]:
    def key(t: str) -> tuple:
        return tuple(int(x) for x in re.findall(r"\d+", t))

    found = [t for t in git("tag", "-l", "v*").stdout.split() if re.fullmatch(r"v\d+(\.\d+)*", t)]
    return sorted(found, key=key)


def cfg() -> dict:
    try:
        return json.loads((ROOT / "fene-app.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def pfade(paths: list[str] | None = None) -> list[str]:
    paths = paths or cfg().get("ui_pfade") or ["frontend/"]
    ohne = [f":!{p}{n}" for p in paths if p.endswith("/") for n in ("package.json", "package-lock.json")]
    nie = [f":(exclude,glob)**/{m}" for m in NIE]
    return [*paths, *ohne, *nie]


def seit(stand: str, alle: list[str]) -> list[str]:
    """Releases nach `stand`, deren Oberfläche sich gegenüber dem vorigen Release geändert hat."""
    if stand not in alle:
        return []
    folge = alle[alle.index(stand) :]
    paare = zip(folge, folge[1:])  # noqa: RUF007 – itertools.pairwise erst ab 3.10, macOS hat 3.9
    return [b for a, b in paare if git("diff", "--quiet", a, b, "--", *pfade()).returncode == 1]


def zeilen(a: str, b: str, paths: list[str]) -> int:
    """Geänderte Zeilen (dazu und weg) zwischen zwei Tags in den Pfaden."""
    out = git("diff", "--numstat", a, b, "--", *pfade(paths)).stdout
    return sum(int(x) for z in out.splitlines() for x in z.split("\t")[:2] if x.isdigit())


def playwright(tag: str) -> str:
    try:
        return str(json.loads(git("show", f"{tag}:gemeinsam/werkzeuge.json").stdout).get("playwright", ""))
    except ValueError:
        return ""


def gruende(stand: str, alle: list[str], heute: float | None = None) -> list[str]:
    """Warum das große Review fällig ist; leer, wenn nicht."""
    liste = seit(stand, alle)
    if not liste:
        return []
    neu, out = alle[-1], []
    gemeinsam = cfg().get("ui_gemeinsam") or []
    if gemeinsam and (n := zeilen(stand, neu, gemeinsam)) > GEMEINSAM_ZEILEN:
        out.append(f"gemeinsame Teile der Oberfläche: {n} Zeilen")
    if (n := zeilen(stand, neu, [])) > UMBAU_ZEILEN:
        out.append(f"großer Umbau: {n} Zeilen")
    alt, jetzt = playwright(stand), playwright(neu)
    if alt and jetzt and alt != jetzt:
        out.append(f"Playwright {alt} → {jetzt}")
    if len(liste) >= FAELLIG:
        out.append(f"{len(liste)} Releases mit Oberflächenänderung")
    else:
        datum = git("log", "-1", "--format=%ct", stand).stdout.strip()
        tage = ((heute or time.time()) - int(datum)) / 86400 if datum.isdigit() else 0
        if tage >= TAGE:
            out.append(f"{int(tage)} Tage seit dem letzten")
    return out


def main(argv: list[str]) -> int:
    if not STAND.exists():
        return 0
    try:
        git("fetch", "-q", "--tags", "origin")  # Tags setzt der Release-Ablauf
    except subprocess.TimeoutExpired:
        pass
    alle = tags()
    if argv[1:] == ["--erledigt"] and alle:
        STAND.write_text(alle[-1] + "\n", encoding="utf-8")
        print(f"Stand des großen UI-Reviews: {alle[-1]} – committen")
        return 0
    stand = STAND.read_text(encoding="utf-8").strip()
    liste, warum = seit(stand, alle), gruende(stand, alle)
    if argv[1:] == ["--zeigen"]:
        print(f"{len(liste)} Releases mit Oberflächenänderung seit dem großen UI-Review ({stand}): "
              f"{' '.join(liste) or 'keine'}; fällig: {'; '.join(warum) or 'nein'}")
    elif warum:
        print(f"› Großes UI-Review fällig seit {stand} ({'; '.join(warum)}) – Grundregeln „Oberflächen-Prüfung“, "
              "danach python3 gemeinsam/ui/ui_zaehler.py --erledigt.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
