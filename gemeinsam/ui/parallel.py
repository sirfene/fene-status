#!/usr/bin/env python3
"""Großer Prüflauf in Teilen gleichzeitig (Fassung 38, Vorschlag Pultnachbar 17.12.2026). Auf dem Mac aufrufen:

    python3 gemeinsam/ui/parallel.py --kerne 2 \\
        "ROLLEN=Notenwart" "ROLLEN=Dirigent" "ROLLEN=Musiker" "TEIL=rest" -- sh tools/ui-pruefung.sh

Jeder Teil ist eine Reihe von NAME=wert (durch Leerzeichen getrennt) und startet den Befehl nach „--“ einmal mit
diesen Werten in der Umgebung. Der Befehl muss sie an den Container weitergeben (docker run -e ROLLEN -e GROESSEN
-e TEIL); im Container wählt fene_ui.durchgaenge() bzw. fene_ui.teil() aus. Die Ausgaben kommen in der Reihenfolge
der Teile, nicht der Fertigstellung – dasselbe wie nacheinander. Am Ende die Summe aus den Zeilen „<n> Befund(e)“.
Exit-Code: der höchste der Teile.

Wie viele gleichzeitig (E60, Betreiber 17.12.2026): höchstens 2 × Kerne des Servers, auf dem die geprüfte Demo
läuft (--kerne, Vorgabe 2 wie s1 – dort laufen auch Kunden und andere Demos), und höchstens Speicher / 600 MB
(Speicher dieses Rechners; unter macOS besser --speicher-mb mit dem der Docker-VM, z. B. colima). Mit 7 Containern
kam die Demo auf s1 nicht mehr nach (Pultnachbar 17.12.). --hoechstens setzt die Zahl fest.
Nur Standardbibliothek, ab Python 3.9.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ZAHL = re.compile(r"^\s*(\d+)\s+Befund", re.MULTILINE)
MB_JE_TEIL = 600


def speicher_mb() -> int:
    try:
        return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20
    except (ValueError, OSError, AttributeError):
        return 4096


def obergrenze(teile: int, kerne: int, mb: int, hoechstens: int = 0) -> int:
    """Wie viele Teile gleichzeitig: fest über hoechstens, sonst min(2 × kerne, mb / 600), mindestens 1."""
    if hoechstens > 0:
        return max(1, min(teile, hoechstens))
    return max(1, min(teile, 2 * max(1, kerne), mb // MB_JE_TEIL))


def lauf(teil: str, befehl: list, ablage: str) -> tuple:
    env = dict(os.environ)
    for paar in teil.split():
        name, sep, wert = paar.partition("=")
        if not sep or not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            raise SystemExit(f"Teil „{teil}“: erwartet NAME=wert, z. B. ROLLEN=Musiker")
        env[name] = wert
    start = time.monotonic()
    with open(ablage, "w", encoding="utf-8") as f:
        rc = subprocess.run(befehl, env=env, stdout=f, stderr=subprocess.STDOUT, check=False).returncode
    return rc, time.monotonic() - start


def main(argv: list | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--" not in argv:
        print("Aufruf: parallel.py [--hoechstens N] TEIL … -- BEFEHL …", file=sys.stderr)
        return 2
    i = argv.index("--")
    ap = argparse.ArgumentParser(prog="parallel.py")
    ap.add_argument("--hoechstens", type=int, default=0, help="genau so viele Teile gleichzeitig (0: nach Grenze)")
    ap.add_argument("--kerne", type=int, default=2, help="Kerne des Servers der geprüften Demo (Vorgabe 2, s1)")
    ap.add_argument("--speicher-mb", type=int, default=0, help="Speicher für die Container (Vorgabe: dieser Rechner)")
    ap.add_argument("teile", nargs="+")
    args = ap.parse_args(argv[:i])
    befehl = argv[i + 1 :]
    if not befehl:
        print("Befehl nach „--“ fehlt", file=sys.stderr)
        return 2
    n = obergrenze(len(args.teile), args.kerne, args.speicher_mb or speicher_mb(), args.hoechstens)
    print(f"{len(args.teile)} Teile, {n} gleichzeitig", file=sys.stderr)
    with tempfile.TemporaryDirectory() as tmp:
        ablagen = [os.path.join(tmp, f"teil-{k}.txt") for k in range(len(args.teile))]
        with ThreadPoolExecutor(max_workers=n) as pool:
            ergebnisse = list(pool.map(lambda k: lauf(args.teile[k], befehl, ablagen[k]), range(len(args.teile))))
        summe, rc_max = 0, 0
        for teil, ablage, (rc, sek) in zip(args.teile, ablagen, ergebnisse):
            with open(ablage, encoding="utf-8", errors="replace") as f:
                text = f.read()
            print(f"===== {teil} (Exit {rc}, {sek / 60:.1f} min)")
            print(text, end="" if text.endswith("\n") or not text else "\n")
            zahlen = ZAHL.findall(text)
            summe += int(zahlen[-1]) if zahlen else 0
            rc_max = max(rc_max, rc)
    print(f"Zusammen: {summe} Befunde aus {len(args.teile)} Teilen")
    return rc_max


if __name__ == "__main__":
    sys.exit(main())
