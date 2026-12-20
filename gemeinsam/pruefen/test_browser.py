"""Browser-Container ohne Speicherabzüge (Fassung 12, Vorschlag Gschafft, Grundregel „Oberflächen-Prüfung“).

Ein abstürzender Browser legt sonst Speicherabzüge von 1–5 GB in den Repo-Ordner (Pultnachbar: 24 GB). Geprüft wird
jede Datei des Repos (*.sh, *.py, *.yml), die ein Playwright-Image nennt: jedes `docker run` darin (Fortsetzungszeilen
mit „\\“ zusammengenommen) braucht `--ulimit core=0` und `--shm-size` (Fassung 42, Vorschlag Pultnachbar 17.12.:
Chromium 1.66 stürzt mit den 64 MB `/dev/shm` von Docker ab; `--shm-size=1g`, nicht `--ipc=host`). Ohne git (Container ohne Repo) wird übersprungen.
"""

from __future__ import annotations

import re
import unittest

from fene import ROOT, git

ENDUNGEN = (".sh", ".py", ".yml", ".yaml")
IMAGE = re.compile(r"playwright[/:]")


def befunde(text: str) -> list[str]:
    """Logische Zeilen mit `docker run` eines Playwright-Images (direkt oder über eine Variable wie PW=…) ohne
    `--ulimit core=0` oder ohne `--shm-size`. Andere Container derselben Datei (Datenbank, Webserver) zählen nicht."""
    if not IMAGE.search(text):
        return []
    zeilen = re.sub(r"\\\n", " ", text).splitlines()
    namen = {m.group(1) for m in re.finditer(r"^\s*(?:export\s+)?([A-Za-z_]\w*)=\S*playwright[/:]", text, re.M)}
    def browser(z: str) -> bool:
        return bool(IMAGE.search(z)) or any(re.search(rf"\$\{{?{n}\b", z) for n in namen)
    return [z.strip()[:120] for z in zeilen if "docker run" in z and browser(z)
            and ("core=0" not in z or "--shm-size" not in z)]


def dateien() -> list[str]:
    try:
        r = git("ls-files")
    except OSError:  # kein git (Container ohne git, tools/abgleich.py)
        return []
    if r.returncode != 0:
        return []
    return [f for f in r.stdout.splitlines() if f.endswith(ENDUNGEN) and not f.startswith("gemeinsam/pruefen/")]


class Browser(unittest.TestCase):
    def test_gegenprobe(self) -> None:
        img = "mcr.microsoft.com/playwright/python:v1.66.1-noble"
        self.assertEqual(befunde(f"docker run --rm --ulimit core=0 --shm-size=1g -v x:/w {img} python t.py\n"), [])
        self.assertEqual(befunde(f'PW={img}\ndocker run --rm --ulimit core=0 --shm-size=1g \\\n  -v x:/w "$PW" sh\n'), [])
        self.assertNotEqual(befunde(f"docker run --rm -v x:/w {img} python t.py\n"), [])
        self.assertNotEqual(befunde(f'PW={img}\ndocker run --rm --network n \\\n  "$PW" sh\n'), [])
        self.assertNotEqual(befunde(f"docker run --rm --ulimit core=0 -v x:/w {img} python t.py\n"), [])  # ohne shm
        self.assertEqual(befunde("docker run --rm postgres:17 true\n"), [])  # kein Browser
        # anderer Container in einer Datei, die auch Playwright startet
        self.assertEqual(befunde(f'PW={img}\ndocker run -d --name web node:22 x\ndocker run --rm --ulimit core=0 --shm-size=1g "$PW" sh\n'), [])

    def test_repo(self) -> None:
        liste = dateien()
        if not liste:
            self.skipTest("braucht git und ein Repo")
        found = []
        for f in liste:
            try:
                text = (ROOT / f).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            found += [f"{f}: {z}" for z in befunde(text)]
        self.assertEqual(found, [], "Browser-Container ohne --ulimit core=0 (Speicherabzüge im Repo-Ordner) oder ohne --shm-size=1g (Abstürze)")


if __name__ == "__main__":
    unittest.main()
