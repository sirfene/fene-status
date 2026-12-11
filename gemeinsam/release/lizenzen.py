"""Lizenzen der Python-Pakete im fertigen Image (Grundregel 5, Fassung 7), läuft IM Image:

    docker run --rm -i --entrypoint python <image> -I - [ausnahme …] < gemeinsam/release/lizenzen.py

Aufgerufen von luecken.sh für jedes Image mit Python. Exit 1, wenn ein installiertes Paket nur unter GPL/AGPL steht
(LGPL geht, bei „A OR B“ genügt eine erlaubte Alternative). Ausnahmen mit Begründung: .lizenzen-ausnahmen im
Wurzelordner der App („paket  # Grund“ je Zeile). Pakete ohne erkennbare Lizenz werden nur genannt.
Nur Standardbibliothek, läuft mit dem Python des Images.
"""

import importlib.metadata as md
import re
import sys

COPYLEFT = re.compile(r"\b(A?GPL|GNU (Affero )?General Public)", re.I)
LESSER = re.compile(r"\b(LGPL|Lesser|Library General Public)", re.I)


def verboten(lizenz):
    teile = [t.strip(" ()") for t in re.split(r"\s+OR\s+|\s*/\s*", lizenz, flags=re.I) if t.strip(" ()")]
    return bool(teile) and all(COPYLEFT.search(t) and not LESSER.search(t) for t in teile)


def lizenzen(meta):
    found = []
    expr = meta.get("License-Expression")
    if expr:
        return [expr]
    for c in meta.get_all("Classifier") or []:
        if c.startswith("License :: "):
            found.append(c.rsplit(" :: ", 1)[-1])
    lic = (meta.get("License") or "").strip()
    if lic and len(lic) < 80 and "\n" not in lic:
        found.append(lic)
    return found


def main():
    ausnahmen = {a.lower().replace("_", "-") for a in sys.argv[1:]}
    bad, unklar = [], []
    for d in md.distributions():
        name = (d.metadata.get("Name") or "?").lower().replace("_", "-")
        lic = lizenzen(d.metadata)
        if not lic:
            unklar.append(name)
        elif name not in ausnahmen and all(verboten(x) for x in lic):
            bad.append(f"{name}: {' / '.join(lic)}")
    if unklar:
        print("Lizenz nicht erkennbar (von Hand prüfen): " + ", ".join(sorted(set(unklar))), file=sys.stderr)
    if bad:
        print("Nur GPL/AGPL – nicht erlaubt (Grundregel 5; Ausnahme mit Grund in .lizenzen-ausnahmen):", file=sys.stderr)
        for b in sorted(bad):
            print("  " + b, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
