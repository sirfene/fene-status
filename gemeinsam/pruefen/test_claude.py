"""Technische Sperren für Agenten (E36): .claude/settings.json der App enthält alle Rückfragen aus
gemeinsam/claude-settings.json (Push, Tag, Release nur mit Freigabe des Betreibers) und erlaubt keine davon pauschal.
Dazu die SessionStart-Hooks: nach einer neuen Fassung sehen (Grundregel 12, Fassung 14) und ans große UI-Review
erinnern (Fassung 31)."""

from __future__ import annotations

import json
import unittest

import fene


class ClaudeTest(unittest.TestCase):
    def test_rueckfragen(self):
        want = json.loads((fene.GEMEINSAM / "claude-settings.json").read_text(encoding="utf-8"))["permissions"]["ask"]
        path = fene.ROOT / ".claude" / "settings.json"
        self.assertTrue(path.exists(), ".claude/settings.json fehlt (eingecheckt, nicht settings.local.json)")
        perms = json.loads(path.read_text(encoding="utf-8")).get("permissions", {})
        missing = [r for r in want if r not in perms.get("ask", [])]
        self.assertEqual(missing, [], f"Rückfrage fehlt in .claude/settings.json: {missing}")
        allowed = [r for r in perms.get("allow", []) if r in want or r in ("Bash(git:*)", "Bash(gh:*)", "Bash(*)")]
        self.assertEqual(allowed, [], f"pauschal erlaubt, obwohl Rückfrage Pflicht: {allowed}")


    def test_sitzungsbeginn(self):
        if (fene.ROOT / "tools" / "abgleich.py").exists():
            self.skipTest("Quelle (fene-app-admin) – holt nichts")
        want = json.loads((fene.GEMEINSAM / "claude-settings.json").read_text(encoding="utf-8"))["hooks"]
        commands = [h["command"] for h in want["SessionStart"][0]["hooks"]]
        path = fene.ROOT / ".claude" / "settings.json"
        self.assertTrue(path.exists(), ".claude/settings.json fehlt (eingecheckt, nicht settings.local.json)")
        entries = json.loads(path.read_text(encoding="utf-8")).get("hooks", {}).get("SessionStart", [])
        have = {h.get("command") for e in entries if e.get("matcher", "") in ("", "*") for h in e.get("hooks", [])}
        missing = [c for c in commands if c not in have]
        self.assertEqual(missing, [], f"SessionStart-Hook fehlt in .claude/settings.json (ohne matcher): {missing}")


if __name__ == "__main__":
    unittest.main()
