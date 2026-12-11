"""Lizenzen (Grundregel 5, Fassung 7): Alle Apps sind proprietär – keine GPL/AGPL-Bibliothek (LGPL unverändert geht).

- Oberfläche: jedes Paket in package-lock.json hat eine Lizenzangabe, keine ist nur GPL/AGPL (bei „A OR B“ genügt
  eine erlaubte).
- Jede direkte Abhängigkeit (pyproject.toml: dependencies, optional-dependencies, dependency-groups; package.json:
  dependencies, devDependencies) steht in docs/lizenzen.md.
Die Python-Pakete samt indirekten prüft der Release-Ablauf im fertigen api-Image (release/lizenzen.py über luecken.sh).
Pfade nach stack.md Vorgabe 6; abweichend in fene-app.json „lizenzen“: {"liste", "pyproject", "package", "lock"}.
Nur Standardbibliothek, ab Python 3.9 (kein tomllib).
"""

from __future__ import annotations

import json
import re
import unittest

import fene

DEFAULTS = {"liste": "docs/lizenzen.md", "pyproject": "backend/pyproject.toml", "package": "frontend/package.json",
            "lock": "frontend/package-lock.json"}  # fmt: skip
COPYLEFT = re.compile(r"\b(A?GPL|GNU (Affero )?General Public)", re.I)
LESSER = re.compile(r"\b(LGPL|Lesser|Library General Public)", re.I)


def verboten(lizenz: str) -> bool:
    """True, wenn keine Alternative erlaubt ist (GPL/AGPL ohne LGPL)."""
    teile = [t.strip(" ()") for t in re.split(r"\s+OR\s+|\s*/\s*", lizenz, flags=re.I) if t.strip(" ()")]
    return bool(teile) and all(COPYLEFT.search(t) and not LESSER.search(t) for t in teile)


def npm_befunde(lock: dict) -> list[str]:
    out = []
    for path, p in (lock.get("packages") or {}).items():
        if not path or p.get("link"):
            continue
        lic = p.get("license")
        if isinstance(lic, dict):
            lic = lic.get("type")
        name = path.rsplit("node_modules/", 1)[-1]
        if not lic:
            out.append(f"{name}: ohne Lizenzangabe")
        elif verboten(str(lic)):
            out.append(f"{name}: {lic}")
    return out


def py_abhaengigkeiten(text: str) -> list[str]:
    """Namen aus den Listen dependencies, optional-dependencies und dependency-groups (ohne tomllib)."""
    names, liste, abschnitt = [], False, ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            abschnitt, liste = s, False
            continue
        if not liste and re.match(r"^[A-Za-z0-9_.-]+\s*=\s*\[", s) and (
            abschnitt in ("[project.optional-dependencies]", "[dependency-groups]")
            or (abschnitt == "[project]" and s.startswith("dependencies"))
        ):
            liste, s = True, s.split("[", 1)[1]
        if liste:
            for m in re.finditer(r"[\"']([A-Za-z0-9][A-Za-z0-9_.-]*)", s.split("#", 1)[0]):
                names.append(m.group(1))
            if "]" in s.split("#", 1)[0]:
                liste = False
    return names


def norm(s: str) -> str:
    return re.sub(r"[-_.]+", "-", s.lower())


def fehlende(namen: list[str], liste: str) -> list[str]:
    doc = norm(liste)
    return [n for n in namen if not re.search(r"(?<![a-z0-9])" + re.escape(norm(n)) + r"(?![a-z0-9])", doc)]


def pfade() -> dict:
    return {**DEFAULTS, **(fene.config().get("lizenzen") or {})}


class Lizenzen(unittest.TestCase):
    def test_oberflaeche_ohne_gpl(self):
        p = pfade()
        if not (fene.ROOT / p["lock"]).exists():
            self.skipTest("keine Oberfläche")
        found = npm_befunde(json.loads(fene.read(p["lock"])))
        self.assertEqual(found, [], "nur freizügig oder LGPL (Grundregel 5):\n" + "\n".join(found[:20]))

    def test_direkte_abhaengigkeiten_in_der_liste(self):
        p = pfade()
        namen = []
        if (fene.ROOT / p["pyproject"]).exists():
            namen += py_abhaengigkeiten(fene.read(p["pyproject"]))
        if (fene.ROOT / p["package"]).exists():
            pk = json.loads(fene.read(p["package"]))
            namen += [*pk.get("dependencies", {}), *pk.get("devDependencies", {})]
        miss = fehlende(namen, fene.read(p["liste"]))
        self.assertEqual(miss, [], f"in {p['liste']} eintragen (Lizenz, Zweck): " + ", ".join(miss))

    def test_gegenprobe(self):
        self.assertTrue(verboten("GPL-3.0-only"))
        self.assertTrue(verboten("AGPL-3.0-or-later"))
        self.assertFalse(verboten("LGPL-3.0-only"))
        self.assertFalse(verboten("(MIT OR GPL-3.0)"))
        self.assertFalse(verboten("MIT"))
        lock = {"packages": {"": {}, "node_modules/a": {"license": "MIT"}, "node_modules/b": {"license": "GPL-2.0"},
                             "node_modules/x/node_modules/c": {}, "node_modules/d": {"license": {"type": "LGPL-2.1"}}}}  # fmt: skip
        self.assertEqual(npm_befunde(lock), ["b: GPL-2.0", "c: ohne Lizenzangabe"])
        py = '[project]\nname = "x"\ndependencies = [\n  "fastapi>=0.1",\n  "psycopg[binary]",  # Treiber\n]\n' \
             '[project.optional-dependencies]\ndev = ["pytest"]\n[dependency-groups]\nlint = [\n "ruff",\n]\n'
        self.assertEqual(py_abhaengigkeiten(py), ["fastapi", "psycopg", "pytest", "ruff"])
        self.assertEqual(fehlende(["fastapi", "py_webauthn", "vue-router", "vite"], "| FastAPI | py-webauthn | vue |"),
                         ["vue-router", "vite"])  # fmt: skip


if __name__ == "__main__":
    unittest.main()
