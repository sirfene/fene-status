"""Gegenprobe zu gemeinsam/release/zwischenspeicher.sh (stack.md Vorgabe 10): Zwischenspeicher der Paketverwaltung
im Image gibt einen Befund, ohne keinen. Läuft ohne Docker über eine Dateiliste als tar (Modus „-“)."""

from __future__ import annotations

import io
import shutil
import subprocess
import tarfile
import unittest
from pathlib import Path

SKRIPT = Path(__file__).resolve().parent.parent / "release" / "zwischenspeicher.sh"


def _tar(*names: str) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as t:
        for n in names:
            info = tarfile.TarInfo(n)
            info.size = 1
            t.addfile(info, io.BytesIO(b"x"))
    return buf.getvalue()


def _run(data: bytes) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["sh", str(SKRIPT), "-"], input=data.decode("latin-1"), capture_output=True,
                          text=True, encoding="latin-1", check=False)  # fmt: skip


@unittest.skipUnless(shutil.which("tar") and shutil.which("sh"), "braucht sh und tar")
class Zwischenspeicher(unittest.TestCase):
    sauber = ("opt/venv/lib/python3.15/site-packages/fastapi/__init__.py", "app/src/x.py", "root/.bashrc",
              "srv/index.html", "home/app/.cache/fontconfig/x")  # fmt: skip

    def test_ohne_zwischenspeicher_kein_befund(self) -> None:
        r = _run(_tar(*self.sauber))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_jeder_zwischenspeicher_ein_befund(self) -> None:
        for pfad, ort in (("root/.cache/uv/wheels-v5/a.whl", "/root/.cache/uv"),
                          ("root/.cache/pip/http/b", "/root/.cache/pip"),
                          ("root/.npm/_cacache/c", "/root/.npm"),
                          ("home/app/.cache/uv/d", "/home/app/.cache/uv")):  # fmt: skip
            with self.subTest(pfad=pfad):
                r = _run(_tar(*self.sauber, pfad))
                self.assertEqual(r.returncode, 1)
                self.assertIn(ort, r.stderr)
                self.assertIn("UV_NO_CACHE=1", r.stderr)


if __name__ == "__main__":
    unittest.main()
