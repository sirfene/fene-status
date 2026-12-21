"""Werkzeuge in genau der Version aus gemeinsam/werkzeuge.json (Fassung 41, ab 46 von selbst gesetzt; stack.md 13).

Playwright (Image und pip) und uv (Image und pip) stehen in Skripten, Dockerfiles, CI und `AGENTS.md` der Apps. Die
Version gibt allein `werkzeuge.json` vor; `gemeinsam/holen.sh` ruft dieses Skript mit `--setzen` auf und hebt jede
Stelle auf die Vorgabe. So ändert keine App bei einem neuen Werkzeug von Hand etwas; sie prüft nur (UI-Prüfung, bei
Playwright der große Prüflauf) und committet. Ausgenommen: `gemeinsam/`, Changelog und Doku (Verlauf, nicht Befehle).

  python3 gemeinsam/werkzeuge.py            Abweichungen zeigen (Exit 1, wenn es welche gibt)
  python3 gemeinsam/werkzeuge.py --setzen   alle Stellen auf die Vorgabe heben, geänderte Dateien nennen
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

GEMEINSAM = Path(__file__).resolve().parent
ROOT = GEMEINSAM.parent
MUSTER = {
    "playwright": re.compile(r"(playwright(?:/python:v|==))(\d+\.\d+\.\d+)"),
    "uv": re.compile(r"((?:astral-sh/uv:|(?<![\w-])uv==))(\d+\.\d+\.\d+)"),
}


VERSION = re.compile(r"\d+\.\d+\.\d+")


def soll() -> dict[str, str]:
    """Vorgabe; nur Werkzeuge aus MUSTER und nur x.y.z (Fassung 53, Sicherheits-Review 21.12.2026: der Wert landet
    in Dockerfiles, CI und Shell-Befehlen aller Apps – ein Tippfehler wäre dort eine Shell-Injection)."""
    v = json.loads((GEMEINSAM / "werkzeuge.json").read_text(encoding="utf-8"))
    if not isinstance(v, dict) or set(v) != set(MUSTER):
        raise SystemExit(f"werkzeuge.json: genau {sorted(MUSTER)} erwartet")
    for name, version in v.items():
        if not isinstance(version, str) or not VERSION.fullmatch(version):
            raise SystemExit(f"werkzeuge.json: {name} {version!r} ist keine Version x.y.z")
    return v


def abweichungen(text: str, vorgabe: dict[str, str]) -> list[str]:
    return [f"{name} {m.group(2)} statt {vorgabe[name]}" for name, rx in MUSTER.items()
            for m in rx.finditer(text) if m.group(2) != vorgabe[name]]  # fmt: skip


def setzen(text: str, vorgabe: dict[str, str]) -> str:
    for name, rx in MUSTER.items():
        text = rx.sub(lambda m, v=vorgabe[name]: m.group(1) + v, text)
    return text


def dateien(root: Path = ROOT) -> list[str]:
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, timeout=30,
                           check=False)  # fmt: skip
    except OSError:
        return []
    if r.returncode != 0:
        return []
    return [f for f in r.stdout.splitlines()
            if (f.endswith((".sh", ".py", ".yml", ".yaml", ".toml")) or f == "AGENTS.md"
                or f.rsplit("/", 1)[-1].startswith("Dockerfile"))
            and not f.startswith("gemeinsam/")]  # fmt: skip


def main(argv: list[str]) -> int:
    vorgabe, found, geaendert = soll(), [], []
    for f in dateien():
        try:
            text = (ROOT / f).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if argv[1:] == ["--setzen"]:
            neu = setzen(text, vorgabe)
            if neu != text:
                (ROOT / f).write_text(neu, encoding="utf-8")
                geaendert.append(f)
        else:
            found += [f"{f}: {a}" for a in abweichungen(text, vorgabe)]
    if geaendert:
        print(f"Werkzeuge auf {vorgabe} gehoben: {' '.join(geaendert)}")
    for z in found:
        print(z)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
