"""Gegenprobe zu gemeinsam/release/signatur-pruefen.sh (Fassung 53, Sicherheits-Review 21.12.2026): statt cosign ein
Skript mit fester Ausgabe; geprüft werden die Entscheidungen, nicht Sigstore selbst."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import fene

A = "sha256:" + "a" * 64
B = "sha256:" + "b" * 64
IMG = "ghcr.io/sirfene/app-api"


class SignaturPruefen(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        # allein, ohne cosign-holen.sh daneben: fehlt cosign, holt es nichts aus dem Netz
        for f in ("signatur-pruefen.sh", "werkzeuge.env"):
            shutil.copy(fene.GEMEINSAM / "release" / f, self.tmp / f)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()

    def cosign(self, digest: str | None) -> None:
        aus = f'echo \'[{{"critical":{{"image":{{"docker-manifest-digest":"{digest}"}}}}}}]\'' if digest else "exit 1"
        (self.bin / "cosign").write_text(f"#!/bin/sh\n{aus}\n")
        (self.bin / "cosign").chmod(0o755)

    def lauf(self, release: str = "") -> subprocess.CompletedProcess:
        env = {"PATH": f"{self.bin}:/usr/bin:/bin", "HOME": str(self.tmp), "TMPDIR": str(self.tmp)}
        if release:
            env["FENE_RELEASE_IMAGES"] = release
        return subprocess.run(["sh", str(self.tmp / "signatur-pruefen.sh"), "app", f"{IMG}:1.2.3"],
                              capture_output=True, text=True, env=env)  # fmt: skip

    def test_gueltig_nennt_den_digest(self) -> None:
        self.cosign(A)
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"Geprüft: {IMG}@{A}", r.stdout)

    def test_ungueltig(self) -> None:
        self.cosign(None)
        self.assertEqual(self.lauf().returncode, 1)

    def test_digest_des_betreibers(self) -> None:
        self.cosign(A)
        self.assertEqual(self.lauf(f"{IMG}@{A}").returncode, 0)
        self.assertEqual(self.lauf(f"{IMG}@{B}").returncode, 1)

    def test_ohne_cosign(self) -> None:
        if os.path.exists("/opt/fene-ausfuehrer/cosign-holen.sh"):
            self.skipTest("Ausführer installiert: würde cosign holen")
        self.assertEqual(self.lauf().returncode, 3)  # warnen
        self.assertEqual(self.lauf(f"{IMG}@{A}").returncode, 1)  # Betreiber-Signatur verlangt: ablehnen

    def test_keine_vorhersagbare_temp_datei(self) -> None:
        self.cosign(A)
        self.lauf()
        self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith("fene-cosign")], [])


if __name__ == "__main__":
    unittest.main()
