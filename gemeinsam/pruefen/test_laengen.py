"""Längengrenzen für Programmdateien und Python-Funktionen (Fassung 22, Durchsicht – gemeinsam/DURCHSICHT.md).

Höchstens 800 Zeilen je Datei und 80 Zeilen je Python-Funktion. Was heute schon länger ist, steht mit seiner
jetzigen Länge in fene-app.json unter „laengen“ ({"<datei>": zeilen, "<datei>::<funktion>": zeilen}) und darf nicht
weiter wachsen; ist es wieder unter der Grenze, muss der Eintrag raus (die Liste bleibt ehrlich). Aufteilen gehört
zur Durchsicht. Nicht gezählt: Tests, Migrationen, erzeugte Dateien (*.d.ts), gemeinsam/, Archiv.
Nur Standardbibliothek; ohne git (Paket ohne Repo) übersprungen.
"""

from __future__ import annotations

import ast
import shutil
import sys
import unittest

import fene

MAX_FILE = 800
MAX_FUNC = 80
SUFFIXES = (".py", ".ts", ".vue", ".js", ".mjs", ".sh")
SKIP_PARTS = {"tests", "test", "e2e", "gemeinsam", "archiv", "node_modules", "dist", "migrations", "versions"}


def counted(path: str, migrations: str | None) -> bool:
    parts = path.split("/")
    if not path.endswith(SUFFIXES) or path.endswith((".d.ts", ".test.ts", ".spec.ts")):
        return False
    if SKIP_PARTS.intersection(parts[:-1]) or parts[-1].startswith("test_"):
        return False
    return not (migrations and path.startswith(migrations.rstrip("/") + "/"))


def lengths(unreadable: list[str] | None = None) -> dict[str, int]:
    """Datei und Python-Funktion → Zeilen, nur was über der Grenze liegt; nicht lesbare Python-Dateien nach unreadable."""
    files = fene.git("ls-files").stdout.split("\n")
    migrations = fene.config().get("migrationen")
    out: dict[str, int] = {}
    for rel in filter(None, files):
        if not counted(rel, migrations):
            continue
        path = fene.ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        n = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        if n > MAX_FILE:
            out[rel] = n
        if rel.endswith(".py"):
            try:
                tree = ast.parse(text)
            except SyntaxError:
                if unreadable is not None:
                    unreadable.append(rel)
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    size = (node.end_lineno or node.lineno) - node.lineno + 1
                    if size > MAX_FUNC:
                        out[f"{rel}::{node.name}"] = max(size, out.get(f"{rel}::{node.name}", 0))
    return out


class LaengenTest(unittest.TestCase):
    def test_grenzen(self):
        if shutil.which("git") is None or fene.git("rev-parse", "--is-inside-work-tree").returncode != 0:
            self.skipTest("kein Git-Repo")
        allowed: dict[str, int] = fene.config().get("laengen") or {}
        unreadable: list[str] = []
        found = lengths(unreadable)
        if unreadable and sys.version_info < (3, 12):  # neuere Syntax (macOS-Python 3.9): sonst still ungemessen
            self.skipTest(f"Python {sys.version_info[0]}.{sys.version_info[1]} liest {unreadable[0]} nicht – in der CI geprüft")
        errors = [f"{rel}: lässt sich nicht lesen (Syntaxfehler)" for rel in unreadable]
        for key, n in sorted(found.items()):
            limit = MAX_FUNC if "::" in key else MAX_FILE
            if key not in allowed:
                errors.append(f"{key}: {n} Zeilen (Grenze {limit}) – aufteilen; nur Bestehendes darf in „laengen“")
            elif n > allowed[key]:
                errors.append(f"{key}: {n} Zeilen, in „laengen“ stehen {allowed[key]} – darf nicht wachsen")
        for key in sorted(set(allowed) - set(found)):
            errors.append(f"{key}: wieder unter der Grenze – Eintrag aus „laengen“ in fene-app.json entfernen")
        self.assertFalse(errors, "Längengrenzen (gemeinsam/DURCHSICHT.md):\n" + "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
