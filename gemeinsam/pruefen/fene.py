"""Gemeinsame Prüfungen aller Fene-Apps (E36): Zugriff auf das Repo der App und ihre Angaben in fene-app.json.

Nur Standardbibliothek, ab Python 3.9 (macOS-Python, CI, Container). Das Repo der App ist der Ordner über
gemeinsam/; abweichend über FENE_APP_ROOT (so prüft tools/abgleich.py der App-Administration eine App mit der
aktuellen Quelle, ohne etwas in ihr zu ändern).
FENE_APP_CONFIG ersetzt fene-app.json (Entwurf prüfen, bevor die App ihn übernimmt).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

GEMEINSAM = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("FENE_APP_ROOT") or GEMEINSAM.parent).resolve()

# Pflichtangaben in fene-app.json (Beispiel: gemeinsam/LIESMICH.md)
REQUIRED = {
    "app": str,
    "changelog": dict,
    "versionen": list,
    "ci": dict,
    "werkzeug": (dict, type(None)),
    "migrationen": (str, type(None)),  # Ordner der Alembic-Migrationen (Fassung 7), null ohne Datenbank
}


def config() -> dict:
    # FENE_APP_CONFIG: Entwurf der Angaben prüfen, bevor die App ihn übernimmt (tools/abgleich.py --entwurf)
    path = Path(os.environ.get("FENE_APP_CONFIG") or ROOT / "fene-app.json")
    if not path.exists():
        raise AssertionError(f"{path} fehlt – Angaben der App für die gemeinsamen Prüfungen (gemeinsam/LIESMICH.md)")
    return json.loads(path.read_text(encoding="utf-8"))


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.exists():
        raise AssertionError(f"{rel} fehlt (Angabe in fene-app.json)")
    return path.read_text(encoding="utf-8")


# --- Veröffentlichte Migrationen bleiben unverändert (Grundregel 4, Fassung 7) -------------------------------------
TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)


def last_release(remote: bool) -> str:
    """Neuester Tag vX.Y.Z – vom Remote (Release-Ablauf, holt ihn flach) oder aus den lokalen Tags; leer ohne Tag."""
    if remote:
        r = git("ls-remote", "--tags", "origin", "refs/tags/v*")
        if r.returncode != 0:
            raise SystemExit(f"git ls-remote: {r.stderr.strip()}")
        tags = [line.rsplit("/", 1)[-1] for line in r.stdout.splitlines() if not line.endswith("^{}")]
    else:
        tags = git("tag", "--list", "v*").stdout.split()
    tags = sorted((t for t in tags if TAG.match(t)), key=lambda t: tuple(int(x) for x in TAG.match(t).groups()))
    if not tags:
        return ""
    if remote and git("rev-parse", "--verify", "--quiet", f"refs/tags/{tags[-1]}").returncode != 0:
        f = git("fetch", "--quiet", "--depth=1", "--no-tags", "origin", f"refs/tags/{tags[-1]}:refs/tags/{tags[-1]}")
        if f.returncode != 0:
            raise SystemExit(f"git fetch {tags[-1]}: {f.stderr.strip()}")
    return tags[-1]


def changed_migrations(ref: str, folder: str) -> list[str]:
    """Migrationen, die es in <ref> gab und die jetzt (Arbeitsstand) geändert, umbenannt oder gelöscht sind."""
    r = git("diff", "--name-status", "--no-renames", ref, "--", folder)
    if r.returncode != 0:
        raise SystemExit(f"git diff {ref}: {r.stderr.strip()}")
    return [line.split("\t", 1)[1] for line in r.stdout.splitlines()
            if line[:1] in ("M", "D", "T") and line.split("\t", 1)[1].endswith(".py")]  # fmt: skip
