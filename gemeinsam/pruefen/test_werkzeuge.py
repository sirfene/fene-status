"""Werkzeuge in genau der Version aus gemeinsam/werkzeuge.json (Fassung 41, stack.md 13): Playwright (Image und pip)
und uv (Image und pip) in Skripten, Dockerfiles, CI und AGENTS.md. Ab Fassung 46 hebt `gemeinsam/holen.sh` die
Stellen selbst (`gemeinsam/werkzeuge.py --setzen`); diese Prüfung fängt, was danach von Hand dazukam.
Anlass: Gschafft mit Playwright 1.46 – dort wirft die Sperre für Service Worker auf `about:blank` (Vorschlag 17.12.).
Ohne git (Container ohne Repo) wird übersprungen."""

from __future__ import annotations

import sys
import unittest

from fene import GEMEINSAM, ROOT

sys.path.insert(0, str(GEMEINSAM))
import werkzeuge


class Werkzeuge(unittest.TestCase):
    def test_vorgabe_nur_versionen(self) -> None:
        """Fassung 53: der Wert landet in Shell-Befehlen aller Apps – nur x.y.z (Gegenprobe mit Injection)."""
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock

        self.assertEqual(set(werkzeuge.soll()), set(werkzeuge.MUSTER))
        for falsch in ({"playwright": "1.66.1; rm -rf ~", "uv": "0.14.0"}, {"playwright": "1.66.1"},
                       {"playwright": "1.66.1", "uv": "0.14.0", "x": "1.0.0"}):  # fmt: skip
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "werkzeuge.json").write_text(json.dumps(falsch))
                with mock.patch.object(werkzeuge, "GEMEINSAM", Path(d)), self.assertRaises(SystemExit):
                    werkzeuge.soll()

    def test_gegenprobe(self) -> None:
        v = {"playwright": "1.66.0", "uv": "0.13.17"}
        gut = "mcr.microsoft.com/playwright/python:v1.66.0-noble pip install playwright==1.66.0\n" \
              "COPY --from=ghcr.io/astral-sh/uv:0.13.17 /uv /bin/uv\npip install uv==0.13.17\n"  # fmt: skip
        self.assertEqual(werkzeuge.abweichungen(gut, v), [])
        alt = "PW=mcr.microsoft.com/playwright/python:v1.46.0-jammy\npip install playwright==1.46.0 uv==0.13.9\n" \
              "ghcr.io/astral-sh/uv:0.13.9-python3.13-trixie-slim\n"  # fmt: skip
        self.assertEqual(len(werkzeuge.abweichungen(alt, v)), 4)
        self.assertEqual(werkzeuge.abweichungen("pip install fene-uv==1.0.0\n", v), [])
        # --setzen hebt jede Stelle und lässt den Rest stehen
        neu = werkzeuge.setzen(alt + "pip install fene-uv==1.0.0\n", v)
        self.assertEqual(werkzeuge.abweichungen(neu, v), [])
        self.assertIn("python:v1.66.0-jammy", neu)
        self.assertIn("uv:0.13.17-python3.13-trixie-slim", neu)
        self.assertIn("fene-uv==1.0.0", neu)

    def test_repo(self) -> None:
        liste = werkzeuge.dateien(ROOT)
        if not liste:
            self.skipTest("braucht git und ein Repo")
        vorgabe, found = werkzeuge.soll(), []
        for f in liste:
            try:
                text = (ROOT / f).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            found += [f"{f}: {a}" for a in werkzeuge.abweichungen(text, vorgabe)]
        self.assertEqual(found, [], f"Werkzeuge nicht wie gemeinsam/werkzeuge.json {vorgabe}: "
                                    "python3 gemeinsam/werkzeuge.py --setzen")  # fmt: skip


if __name__ == "__main__":
    unittest.main()
