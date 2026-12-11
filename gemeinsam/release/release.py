#!/usr/bin/env python3
"""Release ohne Tag-Push (E38): Ein Commit auf main, der den Changelog auf eine neue Version bringt, ist das Release.

    python3 gemeinsam/release/release.py version

gibt die Version aus, wenn sie zu veröffentlichen ist – oberste im Changelog, an allen Stellen aus fene-app.json gleich,
kein „## [Unveröffentlicht]“ oben, Tag v<version> gibt es auf origin noch nicht –, sonst nichts (Exit 0).
Exit 1, wenn die Versionen nicht zusammenpassen oder eine schon veröffentlichte Migration (Stand des letzten Tags)
geändert oder gelöscht ist (Grundregel 4, Fassung 7) – dann baut nichts. Nur Standardbibliothek, ab Python 3.9.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pruefen"))

import fene
from test_changelog import has_unreleased, top_version
from test_versionen import versions


def tag_exists(tag: str) -> bool:
    r = subprocess.run(
        ["git", "ls-remote", "--exit-code", "--tags", "origin", f"refs/tags/{tag}"],
        capture_output=True,
        text=True,
        check=False,
        cwd=fene.ROOT,
    )
    if r.returncode not in (0, 2):
        raise SystemExit(f"git ls-remote: {r.stderr.strip()}")
    return r.returncode == 0


def main() -> int:
    if sys.argv[1:] != ["version"]:
        print(__doc__, file=sys.stderr)
        return 2
    text = fene.read(fene.config()["changelog"].get("datei", "CHANGELOG.md"))
    if has_unreleased(text):
        print("Changelog oben „Unveröffentlicht“ – kein Release.", file=sys.stderr)
        return 0
    top = top_version(text)
    found = set().union(*versions().values())
    if found != {top}:
        print(f"Versionen passen nicht: Changelog {top}, Code {sorted(found)}", file=sys.stderr)
        return 1
    if tag_exists(f"v{top}"):
        print(f"v{top} ist schon veröffentlicht – kein Release.", file=sys.stderr)
        return 0
    folder = fene.config().get("migrationen")
    if folder:
        last = fene.last_release(remote=True)
        bad = fene.changed_migrations(last, folder) if last else []
        if bad:
            print(f"Veröffentlichte Migrationen seit {last} geändert oder gelöscht (nie ändern, neue anlegen): "
                  + ", ".join(bad), file=sys.stderr)  # fmt: skip
            return 1
    print(top)
    return 0


if __name__ == "__main__":
    sys.exit(main())
