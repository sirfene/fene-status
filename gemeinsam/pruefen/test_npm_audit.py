"""Keine bekannten Lücken HIGH/CRITICAL in den ausgelieferten npm-Paketen (Fassung 22, gemeinsam/DURCHSICHT.md).

Für jede eingecheckte package-lock.json: `npm audit --omit=dev --audit-level=high`. Ohne npm, ohne Netz oder ohne
Antwort der Registry übersprungen (die Lückenprüfung im Release-Ablauf prüft das Image ohnehin). Entwicklungspakete
(Vite, Vitest …) landen nicht im Image und zählen hier nicht; sie gehören in die monatliche Durchsicht.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import unittest

import fene


class NpmAuditTest(unittest.TestCase):
    def test_keine_luecken(self):
        npm = shutil.which("npm")
        if npm is None or shutil.which("git") is None:
            self.skipTest("npm oder git fehlt")
        locks = [p for p in fene.git("ls-files", "*package-lock.json").stdout.split("\n")
                 if p and "node_modules/" not in p and not p.startswith("gemeinsam/")]  # fmt: skip
        if not locks:
            self.skipTest("keine package-lock.json")
        errors = []
        for rel in locks:
            folder = (fene.ROOT / rel).parent
            r = subprocess.run([npm, "audit", "--omit=dev", "--json"], cwd=folder, capture_output=True, text=True,
                               timeout=120, check=False)  # fmt: skip
            try:
                data = json.loads(r.stdout or "{}")
            except json.JSONDecodeError:
                self.skipTest(f"npm audit ohne Antwort ({rel})")
            if "error" in data:
                self.skipTest(f"npm audit nicht möglich ({rel}): {str(data['error'])[:120]}")
            counts = (data.get("metadata") or {}).get("vulnerabilities") or {}
            bad = {k: counts.get(k, 0) for k in ("high", "critical") if counts.get(k, 0)}
            if bad:
                names = sorted(n for n, v in (data.get("vulnerabilities") or {}).items()
                               if v.get("severity") in ("high", "critical"))  # fmt: skip
                errors.append(f"{rel}: {bad} – {', '.join(names)[:200]} (npm audit fix, sonst Durchsicht)")
        self.assertFalse(errors, "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
