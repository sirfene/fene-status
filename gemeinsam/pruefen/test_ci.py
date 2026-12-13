"""CI-Abläufe nach Grundregel (E36): sparsam mit Actions-Minuten, Aktionen auf festem Commit, Release nur nach Prüfung.

Die Abläufe selbst bleiben in der App (jede baut anders); geprüft wird, dass sie die gemeinsamen Regeln einhalten.
fene-app.json: "ci": {"pruefung": ".github/workflows/ci.yml", "release": ".github/workflows/images.yml"}.
Ohne YAML-Bibliothek (nur Standardbibliothek): geprüft wird der Text, Einrückung wie üblich zwei Leerzeichen.
"""

from __future__ import annotations

import json
import re
import unittest

import fene

USES = re.compile(r"^\s*(?:-\s*)?uses:\s*(\S+)", re.MULTILINE)
SKIP_VERSION = "!startsWith(github.event.head_commit.message, 'Version ')"


def jobs(text: str) -> dict[str, str]:
    """Jobs der Datei: Name → Block (Zeilen bis zum nächsten Job)."""
    m = re.search(r"^jobs:\s*$", text, re.MULTILINE)
    if not m:
        return {}
    out: dict[str, str] = {}
    name = None
    for line in text[m.end() :].splitlines():
        if re.match(r"^\S", line):
            break
        j = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
        if j:
            name = j.group(1)
            out[name] = ""
        elif name:
            out[name] += line + "\n"
    return out


def check_uses(text: str, allowed: dict) -> list[str]:
    found = []
    for ref in USES.findall(text):
        if ref.startswith("./"):
            continue
        action, _, sha = ref.partition("@")
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            found.append(f"{ref}: nicht auf einen Commit festgelegt")
        elif action not in allowed:
            found.append(f"{action}: nicht in gemeinsam/aktionen.json (erst dort eintragen)")
        elif allowed[action]["sha"] != sha:
            found.append(
                f"{action}: Commit {sha[:10]} statt {allowed[action]['sha'][:10]} ({allowed[action]['version']})"
            )
    return found


def check_pruefung(text: str, release: bool = True) -> list[str]:
    """release=False: statische App ohne Release-Ablauf (E45, ci.release null) – dann entfallen die Regeln für den
    Aufruf aus dem Release-Ablauf (workflow_call, Release-Commit, Gruppe je Ablauf)."""
    found = []
    if not re.search(r"^permissions:", text, re.MULTILINE):
        found.append("keine Rechte oben festgelegt (permissions:)")
    if not re.search(r"^concurrency:", text, re.MULTILINE) or "cancel-in-progress: true" not in text:
        found.append("ältere Läufe werden nicht abgebrochen (concurrency, cancel-in-progress: true)")
    group = re.search(r"^concurrency:\s*\n(?:\s+.*\n)*?\s+group:\s*(.+)$", text, re.MULTILINE)
    if release and (not group or "github.workflow" not in group.group(1)):
        found.append(
            "die Gruppe (concurrency: group) enthält nicht github.workflow: ein übersprungener CI-Lauf bricht dann"
            " die Prüfung im Release-Ablauf ab (Vorschlag Pultnachbar)"
        )
    push = re.search(r"^  push:\s*\n((?:    .*\n)+)", text, re.MULTILINE)
    # Fassung 10 (Vorschlag Pultnachbar): eine App mit Release-Ablauf darf die CI auf main weglassen – der
    # Release-Ablauf prüft vollständig; dann müssen aber Pull Requests geprüft werden
    pr = re.search(r"^  pull_request:", text, re.MULTILINE)
    if release and not push and not pr:
        found.append("prüft weder Pushes auf main noch Pull Requests (push oder pull_request fehlt)")
    if not release or not push:
        pass
    elif SKIP_VERSION not in text:
        found.append("Release-Commit „Version …“ wird auf main doppelt geprüft (Bedingung fehlt)")
    elif not re.search(r"github\.workflow\s*[!=]=", text):
        found.append(
            "die Bedingung überspringt die Prüfung auch im Release-Lauf (workflow_call erbt das Ereignis):"
            " github.workflow != '<Name dieses Ablaufs>' || … (E38)"
        )
    if release and not re.search(r"^  workflow_call:", text, re.MULTILINE):
        found.append("nicht vom Release-Ablauf aufrufbar (workflow_call)")
    if (push or not release) and (not push or not re.search(r"paths(-ignore)?:", push.group(1))):
        found.append("Push startet auch bei reiner Doku (paths oder paths-ignore fehlt)")
    js = jobs(text)
    if len(js) != 1:
        found.append(f"{len(js)} Jobs statt einem (jeder Job wird auf volle Minuten aufgerundet)")
    if "gemeinsam/pruefen" not in text:
        found.append("die gemeinsamen Prüfungen (gemeinsam/pruefen) laufen nicht mit")
    return found + check_timeouts(js)


def check_timeouts(js: dict[str, str]) -> list[str]:
    return [f"Job {n}: ohne timeout-minutes" for n, b in js.items() if "runs-on:" in b and "timeout-minutes:" not in b]


RELEASE_STEPS = {
    "gemeinsam/release/release.py version": "bestimmt die Version nicht über gemeinsam/release/release.py (E38)",
    "gemeinsam/release/luecken.sh": "prüft die Images nicht auf Lücken (gemeinsam/release/luecken.sh, E39)",
    "gemeinsam/release/signieren.sh": "signiert die Images nicht (gemeinsam/release/signieren.sh, E39)",
    "gemeinsam/release/tag-setzen.sh": "setzt den Tag nicht selbst (gemeinsam/release/tag-setzen.sh, E38)",
    "id-token: write": "darf nicht keyless signieren (permissions: id-token: write)",
    "contents: write": "darf den Tag nicht setzen (permissions: contents: write)",
}


def check_release(text: str, pruefung: str) -> list[str]:
    """Release ohne Tag-Push (E38): Version-Commit auf main → prüfen, bauen, Lücken prüfen, hochladen, signieren,
    Tag setzen. Tags von Hand starten nichts mehr."""
    found = []
    if not re.search(r"^permissions:", text, re.MULTILINE):
        found.append("keine Rechte oben festgelegt (permissions:)")
    push = re.search(r"^  push:\s*\n((?:    .*\n)+)", text, re.MULTILINE)
    if not push or not re.search(r"branches:\s*\[\s*main\s*\]", push.group(1)) or "CHANGELOG.md" not in push.group(1):
        found.append("startet nicht beim Version-Commit auf main (push: branches: [main], paths: [CHANGELOG.md])")
    if re.search(r"^\s*tags:", text, re.MULTILINE):
        found.append("startet noch beim Tag – Tags setzt der Ablauf selbst (E38)")
    if f"uses: ./{pruefung}" not in text:
        found.append(f"ruft die Prüfung ./{pruefung} nicht vor dem Bauen auf")
    found += [msg for key, msg in RELEASE_STEPS.items() if key not in text]
    if text.find("gemeinsam/release/luecken.sh") > text.find("gemeinsam/release/signieren.sh") >= 0:
        found.append("Lückenprüfung erst nach dem Signieren (vorher prüfen, dann hochladen)")
    return found + check_timeouts(jobs(text))


class CiTest(unittest.TestCase):
    def setUp(self):
        self.cfg = fene.config()["ci"]
        self.allowed = json.loads((fene.GEMEINSAM / "aktionen.json").read_text(encoding="utf-8"))

    def test_pruefung(self):
        text = fene.read(self.cfg["pruefung"])
        found = check_pruefung(text, self.cfg["release"] is not None) + check_uses(text, self.allowed)
        self.assertEqual(found, [], "\n".join(found))

    def test_release(self):
        if self.cfg["release"] is None:
            self.skipTest("statische App ohne Release-Ablauf (E45)")
        text = fene.read(self.cfg["release"])
        found = check_release(text, self.cfg["pruefung"]) + check_uses(text, self.allowed)
        self.assertEqual(found, [], "\n".join(found))

    def test_weitere_ablaeufe(self):
        wf = fene.ROOT / ".github" / "workflows"
        for path in sorted(wf.glob("*.y*ml")) if wf.is_dir() else []:
            found = check_uses(path.read_text(encoding="utf-8"), self.allowed)
            self.assertEqual(found, [], f"{path.name}: " + "\n".join(found))

    def test_vorlage_release(self):
        text = (fene.GEMEINSAM / "release" / "vorlage-release.yml").read_text(encoding="utf-8")
        found = check_release(text, ".github/workflows/ci.yml") + check_uses(text, self.allowed)
        self.assertEqual(found, [], "\n".join(found))

    def test_gegenprobe_release(self):
        ok = (
            "on:\n  push:\n    branches: [main]\n    paths: [CHANGELOG.md]\npermissions:\n  contents: read\n"
            "jobs:\n  version:\n    runs-on: x\n    timeout-minutes: 2\n"
            "    steps:\n      - run: python3 gemeinsam/release/release.py version\n"
            "  pruefen:\n    uses: ./.github/workflows/ci.yml\n"
            "  bauen:\n    runs-on: x\n    timeout-minutes: 30\n    permissions:\n      id-token: write\n"
            "      contents: write\n    steps:\n      - run: gemeinsam/release/luecken.sh a\n"
            "      - run: gemeinsam/release/signieren.sh a\n      - run: gemeinsam/release/tag-setzen.sh 1.0.0\n"
        )
        self.assertEqual(check_release(ok, ".github/workflows/ci.yml"), [])
        for bad in (
            ok.replace("paths: [CHANGELOG.md]", "paths: [x]"),
            ok.replace("    branches: [main]\n", "    tags: [v*]\n"),
            ok.replace("uses: ./.github", "uses: ./x"),
            ok.replace("      id-token: write\n", ""),
            ok.replace("gemeinsam/release/tag-setzen.sh 1.0.0", "echo"),
            ok.replace(
                "luecken.sh a\n      - run: gemeinsam/release/signieren.sh a",
                "signieren.sh a\n      - run: gemeinsam/release/luecken.sh a",
            ),
            ok.replace("    timeout-minutes: 30\n", ""),
        ):
            self.assertNotEqual(check_release(bad, ".github/workflows/ci.yml"), [], bad)

    def test_gegenprobe(self):
        ok = (
            'on:\n  push:\n    branches: [main]\n    paths-ignore: ["docs/**"]\n  workflow_call:\n'
            "permissions:\n  contents: read\nconcurrency:\n  group: ci-${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true\n"
            f"jobs:\n  pruefen:\n    if: github.workflow != 'CI' || {SKIP_VERSION}\n    runs-on: ubuntu-latest\n    timeout-minutes: 15\n"
            "    steps:\n      - run: python3 -m unittest discover -s gemeinsam/pruefen\n"
        )
        self.assertEqual(check_pruefung(ok), [])
        # Fassung 10: ohne push auf main, dafür Pull Requests (Release-Ablauf prüft main)
        nur_pr = ok.replace('  push:\n    branches: [main]\n    paths-ignore: ["docs/**"]\n', "  pull_request:\n")
        self.assertEqual(check_pruefung(nur_pr), [])
        self.assertNotEqual(check_pruefung(nur_pr.replace("  pull_request:\n", "")), [])
        for bad in (
            ok.replace('    paths-ignore: ["docs/**"]\n', ""),
            ok.replace("  workflow_call:\n", ""),
            ok.replace("cancel-in-progress: true", "cancel-in-progress: false"),
            ok.replace("ci-${{ github.workflow }}-${{ github.ref }}", "ci-${{ github.ref }}"),
            ok.replace(SKIP_VERSION, "true"),
            ok.replace("github.workflow != 'CI' || ", ""),
            ok.replace("    timeout-minutes: 15\n", ""),
            ok + "  zweiter:\n    runs-on: x\n    timeout-minutes: 1\n",
            ok.replace("gemeinsam/pruefen", "tools"),
        ):
            self.assertNotEqual(check_pruefung(bad), [], bad)
        statisch = (
            'on:\n  push:\n    branches: [main]\n    paths-ignore: ["history/**"]\n'
            "permissions:\n  contents: read\nconcurrency:\n  group: ci\n  cancel-in-progress: true\n"
            "jobs:\n  pruefen:\n    runs-on: ubuntu-latest\n    timeout-minutes: 5\n"
            "    steps:\n      - run: python3 -m unittest discover -s gemeinsam/pruefen\n"
        )
        self.assertEqual(check_pruefung(statisch, release=False), [])
        self.assertNotEqual(check_pruefung(statisch), [])
        self.assertNotEqual(check_pruefung(statisch.replace('    paths-ignore: ["history/**"]\n', ""), release=False), [])
        allowed = {"actions/checkout": {"sha": "a" * 40, "version": "v1"}}
        self.assertEqual(check_uses("- uses: actions/checkout@" + "a" * 40, allowed), [])
        self.assertNotEqual(check_uses("- uses: actions/checkout@v4", allowed), [])
        self.assertNotEqual(check_uses("- uses: actions/checkout@" + "b" * 40, allowed), [])
        self.assertNotEqual(check_uses("- uses: fremd/aktion@" + "a" * 40, allowed), [])


if __name__ == "__main__":
    unittest.main()
