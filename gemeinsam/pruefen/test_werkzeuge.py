"""Werkzeuge in genau der Version aus gemeinsam/werkzeuge.json (Fassung 41, stack.md 13): Playwright (Image und pip)
und uv (Image und pip) in jeder Datei des Repos (*.sh, *.py, *.yml, *.toml, Dockerfile). Die App-Administration hebt
die Versionen zentral, immer auf die neueste, nach grüner Gegenprobe; die Apps ziehen beim Übernehmen nach.
Anlass: Gschafft mit Playwright 1.46 – dort wirft die Sperre für Service Worker auf `about:blank` (Vorschlag 17.12.).
Ohne git (Container ohne Repo) wird übersprungen."""

from __future__ import annotations

import json
import re
import unittest

from fene import GEMEINSAM, ROOT, git

MUSTER = {
    "playwright": re.compile(r"playwright(?:/python:v|==)(\d+\.\d+\.\d+)"),
    "uv": re.compile(r"(?:astral-sh/uv:|(?<![\w-])uv==)(\d+\.\d+\.\d+)"),
}


def soll() -> dict[str, str]:
    return json.loads((GEMEINSAM / "werkzeuge.json").read_text(encoding="utf-8"))


def abweichungen(text: str, vorgabe: dict[str, str]) -> list[str]:
    return [f"{name} {m.group(1)} statt {vorgabe[name]}" for name, rx in MUSTER.items()
            for m in rx.finditer(text) if m.group(1) != vorgabe[name]]  # fmt: skip


def dateien() -> list[str]:
    try:
        r = git("ls-files")
    except OSError:
        return []
    if r.returncode != 0:
        return []
    return [f for f in r.stdout.splitlines()
            if (f.endswith((".sh", ".py", ".yml", ".yaml", ".toml")) or f.rsplit("/", 1)[-1].startswith("Dockerfile"))
            and not f.startswith("gemeinsam/pruefen/")]  # fmt: skip


class Werkzeuge(unittest.TestCase):
    def test_gegenprobe(self) -> None:
        v = {"playwright": "1.66.0", "uv": "0.13.17"}
        gut = "mcr.microsoft.com/playwright/python:v1.66.0-noble pip install playwright==1.66.0\n" \
              "COPY --from=ghcr.io/astral-sh/uv:0.13.17 /uv /bin/uv\npip install uv==0.13.17\n"  # fmt: skip
        self.assertEqual(abweichungen(gut, v), [])
        alt = "PW=mcr.microsoft.com/playwright/python:v1.46.0-jammy\npip install playwright==1.46.0 uv==0.13.9\n" \
              "ghcr.io/astral-sh/uv:0.13.9-python3.13-trixie-slim\n"  # fmt: skip
        self.assertEqual(len(abweichungen(alt, v)), 4)
        self.assertEqual(abweichungen("pip install fene-uv==1.0.0\n", v), [])

    def test_repo(self) -> None:
        liste = dateien()
        if not liste:
            self.skipTest("braucht git und ein Repo")
        vorgabe, found = soll(), []
        for f in liste:
            try:
                text = (ROOT / f).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            found += [f"{f}: {a}" for a in abweichungen(text, vorgabe)]
        self.assertEqual(found, [], f"Werkzeuge nicht in der Version aus gemeinsam/werkzeuge.json {vorgabe}")


if __name__ == "__main__":
    unittest.main()
