"""Caddy der App begrenzt die Größe von Anfragen (Fassung 17, Grundregel „Eingaben von außen“, docs/angriffe.md der
App-Administration).

Angriffsprobe 12.12.2026: ohne Grenze nahm eine API unangemeldet 400 MB an und stieg auf 1 GB Speicher. Der
Server-Eingang begrenzt jede App auf 150 MB; jede Caddy-Datei der App, die an eine API weiterreicht
(`reverse_proxy`), setzt zusätzlich eine eigene, enge Grenze (`request_body { max_size … }`) nach ihrer größten echten
Anfrage. Ohne git (Container ohne Repo) wird übersprungen.
"""

from __future__ import annotations

import re
import unittest

from fene import ROOT, git

GRENZE = re.compile(r"request_body\s*\{[^}]*\bmax_size\s+\d+\s*[KMG]B", re.S)


def befund(text: str) -> bool:
    """Wahr, wenn die Datei weiterreicht, aber keine Grenze für Anfragen setzt."""
    ohne_kommentare = re.sub(r"(?m)^\s*#.*$", "", text)
    return "reverse_proxy" in ohne_kommentare and not GRENZE.search(ohne_kommentare)


def dateien() -> list[str]:
    try:
        r = git("ls-files")
    except OSError:  # kein git (Container ohne git, tools/abgleich.py)
        return []
    if r.returncode != 0:
        return []
    return [f for f in r.stdout.splitlines() if re.search(r"(^|/)Caddyfile[^/]*$|\.caddy$", f)]


class Caddy(unittest.TestCase):
    def test_gegenprobe(self) -> None:
        self.assertTrue(befund(":8100 {\n\thandle /api/* {\n\t\treverse_proxy api:8000\n\t}\n}\n"))
        self.assertFalse(befund(":8100 {\n\trequest_body {\n\t\tmax_size 40MB\n\t}\n\treverse_proxy api:8000\n}\n"))
        self.assertTrue(befund("# request_body { max_size 40MB }\n:1 {\n\treverse_proxy a:1\n}\n"))
        self.assertFalse(befund(":1 {\n\tfile_server\n}\n"))  # reicht nicht weiter

    def test_repo(self) -> None:
        liste = dateien()
        if not liste:
            self.skipTest("braucht git und ein Repo")
        found = [f for f in liste if befund((ROOT / f).read_text(encoding="utf-8"))]
        self.assertEqual(found, [], "Caddy reicht an die API weiter, ohne die Größe von Anfragen zu begrenzen "
                                    "(request_body { max_size … } nach der größten echten Anfrage)")


if __name__ == "__main__":
    unittest.main()
