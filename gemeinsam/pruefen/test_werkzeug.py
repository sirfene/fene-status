"""Werkzeug der App nach der Ausführer-Schnittstelle (E36, docs/ausfuehrer-schnittstelle.md der App-Administration).

Läuft gegen das echte Werkzeug in einer leeren Umgebung (Kopie des Ordners deploy/ in ein Wegwerf-Verzeichnis, keine
Instanzen) mit Stellvertretern für docker, restic, curl, wget, sudo und systemctl, die jeden Aufruf nur mitschreiben.
Geprüft wird, was für jede App gleich ist:
- faehigkeiten: JSON-Liste aus a–z, 0–9, -; liste --json: []; kennzahlen --alle: {}
- unbekannter Befehl, ungültiger Kurzname, ungültige Version, unbekanntes Argument hinter deploy: Exit 2
- bei ungültigen Angaben wird nichts aufgerufen (kein docker, kein restic …) – geprüfte Angaben vor jedem Aufruf
- unbekannter (gültig geschriebener) Kurzname: Exit 2
- jeder Aufruf aus gemeinsam/auftraege.json, wie der Ausführer ihn aus den Angaben der Verwaltung baut, wird mit
  FENE_NUR_PRUEFEN=1 angenommen: Exit 0, nichts aufgerufen (Fassung 47; Anlass: „Kunde“ schickte `--art kapelle`,
  das Werkzeug von Gschafft kannte nur `gemeinde`)
Braucht bash und python3, Linux (CI, Container); unter macOS ohne GNU-Werkzeuge übersprungen.

fene-app.json: "werkzeug": {"datei": "deploy/pn", "kern_env": "PN_VERSION=0.0.0", "umgebung": {"PN_EINGANG": "{H}/eingang"}}
oder "werkzeug": null für eine App ohne Instanzen; "auftraege": ["update"] beschränkt die Aufrufe aus
auftraege.json auf diese Auftragsarten (die App-Administration selbst bekommt nur Updates).
"""

from __future__ import annotations

import json
import platform
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import fene

STUBS = ("docker", "restic", "curl", "wget", "sudo", "systemctl")
BAD_NAMES = ["../x", "a;b", "Gross", "-x", "x", "$(id)", "a b", "a" * 31, "ab/cd", "äb"]
WITH_NAME = {  # Befehl → weitere (gültige) Angaben hinter dem Kurznamen
    "neustart": [],
    "sichern": [],
    "stilllegen": [],
    "abgeben": [],
    "kennzahlen": [],
    "admin-zugang": ["a@example.org"],
    "erster-admin": ["Erika Muster", "a@example.org"],
    "anlegen": ["Name der Instanz", "--art", "test"],
    "uebernehmen": ["--art", "test"],
}
BY_FEATURE = {"ruhen": ["ruhen", "wecken"], "anhalten": ["anhalten"]}


@unittest.skipIf(platform.system() != "Linux", "nur unter Linux (CI oder Container)")
class WerkzeugTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cfg = fene.config()["werkzeug"]
        if not cfg:
            raise unittest.SkipTest("App ohne Werkzeug")
        cls.cfg = cfg
        cls.tmp = tempfile.TemporaryDirectory()
        h = Path(cls.tmp.name)
        src = fene.ROOT / cfg["datei"]
        shutil.copytree(src.parent, h / src.parent.name)
        cls.tool = h / src.parent.name / src.name
        (h / "instanzen").mkdir()
        (h / "daten").mkdir()
        (h / "bin").mkdir()
        (h / ".env").write_text(cfg.get("kern_env", "") + "\n", encoding="utf-8")
        cls.log = h / "aufrufe.log"
        for name in STUBS:
            stub = h / "bin" / name
            stub.write_text(f'#!/bin/sh\necho "{name} $*" >> "{cls.log}"\nexit 0\n', encoding="utf-8")
            stub.chmod(0o755)
        cls.env = {
            "PATH": f"{h / 'bin'}:/usr/local/bin:/usr/bin:/bin",
            "HOME": str(h),
            "LANG": "C.UTF-8",
        }
        cls.env.update({k: v.replace("{H}", str(h)) for k, v in cfg.get("umgebung", {}).items()})
        cls.h = h
        cls.features = cls.run_tool("faehigkeiten")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def run_tool(cls, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
        if cls.log.exists():
            cls.log.unlink()
        return subprocess.run(
            ["bash", str(cls.tool), *args],
            cwd=cls.h,
            env={**cls.env, **(env or {})},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def calls(self) -> str:
        return self.log.read_text(encoding="utf-8") if self.log.exists() else ""

    def feature_list(self) -> list[str]:
        r = self.features
        if r.returncode == 2:
            return []
        return json.loads(r.stdout)

    def test_faehigkeiten(self):
        r = self.features
        self.assertIn(r.returncode, (0, 2), r.stderr)
        if r.returncode == 0:
            data = json.loads(r.stdout)
            self.assertIsInstance(data, list)
            for f in data:
                self.assertRegex(f, r"^[a-z0-9-]+$")
            self.assertEqual(len(data), len(set(data)))

    def test_liste_leer(self):
        r = self.run_tool("liste", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [])

    def test_kennzahlen_alle_leer(self):
        r = self.run_tool("kennzahlen", "--alle")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {})

    def test_unbekannter_befehl(self):
        r = self.run_tool("gibtsnicht")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.calls(), "")

    def commands(self) -> dict[str, list[str]]:
        out = dict(WITH_NAME)
        for feature, cmds in BY_FEATURE.items():
            if feature in self.feature_list():
                out.update({c: [] for c in cmds})
        return out

    def test_ungueltiger_kurzname_ohne_aufruf(self):
        for cmd, rest in self.commands().items():
            for name in BAD_NAMES:
                with self.subTest(befehl=cmd, kurzname=name):
                    r = self.run_tool(cmd, name, *rest)
                    self.assertEqual(r.returncode, 2, f"Exit {r.returncode}: {r.stderr[-300:]}")
                    self.assertEqual(self.calls(), "", "bei ungültiger Angabe aufgerufen")

    def test_unbekannter_kurzname(self):
        for cmd, rest in self.commands().items():
            with self.subTest(befehl=cmd):
                if cmd in ("anlegen", "uebernehmen"):
                    continue  # legen eine neue Instanz an: der Name ist dort gerade unbekannt
                r = self.run_tool(cmd, "gibtsnicht", *rest)
                self.assertEqual(r.returncode, 2, f"Exit {r.returncode}: {r.stderr[-300:]}")

    def test_angaben_der_verwaltung(self):
        """Was die Verwaltung schickt, nimmt das Werkzeug an (nur prüfen, nichts tun)."""
        data = json.loads((fene.GEMEINSAM / "auftraege.json").read_text(encoding="utf-8"))
        nur = self.cfg.get("auftraege")  # z. B. die Verwaltung selbst: nur ["update"]
        for a in data["auftraege"]:
            if (a.get("merkmal") and a["merkmal"] not in self.feature_list()) or (nur and a["kind"] not in nur):
                continue
            with self.subTest(aufruf=" ".join(a["argv"])):
                r = self.run_tool(*a["argv"], env={"FENE_NUR_PRUEFEN": "1"})
                self.assertEqual(r.returncode, 0, f"Exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}")
                self.assertEqual(self.calls(), "", "mit FENE_NUR_PRUEFEN=1 aufgerufen")

    def test_deploy_angaben(self):
        for args in (["deploy", "1.2"], ["deploy", "1.2.3;id"], ["deploy", "$(id)"]):
            with self.subTest(args=args):
                r = self.run_tool(*args)
                self.assertEqual(r.returncode, 2, r.stderr[-300:])
                self.assertEqual(self.calls(), "")
        r = self.run_tool("deploy", "1.2.3", "--gibtsnicht")
        self.assertEqual(r.returncode, 2, "unbekanntes Argument hinter deploy <version> nicht still übergehen")
        if "deploy-nur" in self.feature_list():
            r = self.run_tool("deploy", "1.2.3", "--nur", "../x")
            self.assertEqual(r.returncode, 2, r.stderr[-300:])
            self.assertEqual(self.calls(), "")

    def test_ausgaben_ohne_geheimnisse(self):
        """Fehlertexte nennen nie Inhalte der .env (Stichprobe: Wert aus kern_env)."""
        secret = "geheim-" + "x" * 12
        env = self.h / ".env"
        before = env.read_text(encoding="utf-8")
        env.write_text(before + f"PROBE_SECRET={secret}\n", encoding="utf-8")
        try:
            outs = [self.run_tool("gibtsnicht"), self.run_tool("neustart", "../x"), self.run_tool("liste", "--json")]
        finally:
            env.write_text(before, encoding="utf-8")
        for r in outs:
            self.assertNotIn(secret, r.stdout + r.stderr)


class GegenprobeTest(unittest.TestCase):
    """Die Liste der ungültigen Kurznamen passt zur Regel der Schnittstelle (^[a-z][a-z0-9-]{1,29}$)."""

    def test_namen(self):
        rule = re.compile(r"^[a-z][a-z0-9-]{1,29}$")
        self.assertEqual([n for n in BAD_NAMES if rule.match(n)], [])
        self.assertTrue(rule.match("gibtsnicht"))


if __name__ == "__main__":
    unittest.main()
