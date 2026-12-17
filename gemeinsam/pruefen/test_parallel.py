"""Großer Prüflauf in Teilen (gemeinsam/ui, Fassung 38): Auswahl aus der Umgebung, Ausgabe in der Reihenfolge der
Teile wie nacheinander, Summe der Befunde, Exit-Code des schlechtesten Teils."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import unittest
from unittest import mock

import fene

sys.path.insert(0, str(fene.GEMEINSAM / "ui"))
import fene_ui
import parallel

# Teil gibt Befunde aus; der erste Teil schläft am längsten, damit er als letzter fertig wird
SKRIPT = 'sleep "${S:-0}"; echo "Teil $NAME"; echo "${N:-0} Befunde"; exit "${RC:-0}"'


def starten(*argv: str) -> tuple:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = parallel.main(list(argv))
    return rc, out.getvalue()


class AuswahlTest(unittest.TestCase):
    def test_ohne_angaben_alles(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(len(fene_ui.durchgaenge(["a", "b"])), 2 * len(fene_ui.GROESSEN))
            self.assertTrue(fene_ui.teil("rest"))

    def test_auswahl_in_fester_reihenfolge(self):
        with mock.patch.dict(os.environ, {"ROLLEN": "b", "GROESSEN": "gross,handy", "TEIL": "klicken"}, clear=True):
            got = [(r, g) for r, g, _ in fene_ui.durchgaenge(["a", "b"])]
            self.assertEqual(got, [("b", "handy"), ("b", "gross")])
            self.assertTrue(fene_ui.teil("klicken"))
            self.assertFalse(fene_ui.teil("rest"))

    def test_tippfehler_bricht_ab(self):
        with mock.patch.dict(os.environ, {"GROESSEN": "hand"}, clear=True), self.assertRaises(ValueError):
            fene_ui.durchgaenge(["a"])


class ParallelTest(unittest.TestCase):
    def test_reihenfolge_und_summe_wie_nacheinander(self):
        teile = ["NAME=eins S=1 N=2", "NAME=zwei N=0", "NAME=drei N=5"]
        rc, out = starten(*teile, "--", "sh", "-c", SKRIPT)
        self.assertEqual(rc, 0)
        self.assertLess(out.index("Teil eins"), out.index("Teil zwei"))
        self.assertLess(out.index("Teil zwei"), out.index("Teil drei"))
        self.assertIn("Zusammen: 7 Befunde aus 3 Teilen", out)
        rc1, nach = starten("--hoechstens", "1", *teile, "--", "sh", "-c", SKRIPT)
        weg = [z for z in out.splitlines() if not z.startswith("=====")]
        self.assertEqual(weg, [z for z in nach.splitlines() if not z.startswith("=====")])

    def test_obergrenze_nach_server_und_speicher(self):
        self.assertEqual(parallel.obergrenze(7, kerne=2, mb=16000), 4)  # s1: 2 Kerne → 4
        self.assertEqual(parallel.obergrenze(7, kerne=8, mb=2000), 3)  # Speicher begrenzt
        self.assertEqual(parallel.obergrenze(2, kerne=8, mb=16000), 2)  # nicht mehr als Teile
        self.assertEqual(parallel.obergrenze(7, kerne=0, mb=100), 1)  # mindestens einer
        self.assertEqual(parallel.obergrenze(7, kerne=2, mb=16000, hoechstens=6), 6)  # fest gesetzt

    def test_exit_des_schlechtesten_teils(self):
        rc, out = starten("NAME=a", "NAME=b RC=3", "--", "sh", "-c", SKRIPT)
        self.assertEqual(rc, 3)
        self.assertIn("(Exit 3,", out)

    def test_falscher_teil_und_fehlender_befehl(self):
        with self.assertRaises(SystemExit):
            starten("rollen=x", "--", "true")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(parallel.main(["NAME=a"]), 2)


if __name__ == "__main__":
    unittest.main()
