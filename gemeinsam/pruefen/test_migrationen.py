"""Veröffentlichte Migrationen bleiben unverändert (Grundregel 4, Fassung 7).

Der Release-Ablauf prüft gegen den neuesten Tag auf origin (release.py version, Exit 1). Hier dasselbe vorab gegen
den neuesten lokalen Tag, wenn git und Tags da sind (Mac); in der CI ohne git übersprungen. Dazu eine Gegenprobe in
einem Wegwerf-Repo: geändert und gelöscht geben einen Befund, neu angelegt keinen.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import fene

GIT = shutil.which("git")


@unittest.skipUnless(GIT, "braucht git")
class Migrationen(unittest.TestCase):
    def test_arbeitsstand_gegen_letzten_tag(self):
        folder = fene.config().get("migrationen")
        if not folder or not (fene.ROOT / ".git").exists():
            self.skipTest("keine Migrationen oder kein Git-Repo")
        last = fene.last_release(remote=False)
        if not last:
            self.skipTest("kein lokaler Tag v*")
        bad = fene.changed_migrations(last, folder)
        self.assertEqual(bad, [], f"seit {last} geändert oder gelöscht – nie ändern, eine neue Migration anlegen")

    def test_gegenprobe(self):
        d = Path(tempfile.mkdtemp())
        try:
            env = {**os.environ, "GIT_AUTHOR_NAME": "p", "GIT_AUTHOR_EMAIL": "p@example.org",
                   "GIT_COMMITTER_NAME": "p", "GIT_COMMITTER_EMAIL": "p@example.org"}  # fmt: skip

            def g(*a: str) -> None:
                subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True)

            g("init", "-q")
            v = d / "m"
            v.mkdir()
            (v / "0001_a.py").write_text("a\n")
            (v / "0002_b.py").write_text("b\n")
            g("add", "-A")
            g("commit", "-qm", "x")
            g("tag", "v1.0.0")
            old = fene.ROOT
            fene.ROOT = d
            try:
                self.assertEqual(fene.last_release(remote=False), "v1.0.0")
                (v / "0003_c.py").write_text("c\n")  # neu: erlaubt
                self.assertEqual(fene.changed_migrations("v1.0.0", "m"), [])
                (v / "0001_a.py").write_text("a geändert\n")
                (v / "0002_b.py").unlink()
                self.assertEqual(fene.changed_migrations("v1.0.0", "m"), ["m/0001_a.py", "m/0002_b.py"])
            finally:
                fene.ROOT = old
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
