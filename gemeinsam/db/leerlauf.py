#!/usr/bin/env python3
"""Leerlauf-Probe (Grundregel „Leerlauf“, Fassung 28): Was tut eine Instanz, wenn niemand sie benutzt?

Misst über eine Zeitspanne (Vorgabe 3 Minuten), ohne die App zu benutzen:
- je Container die CPU-Zeit (cgroup `cpu.stat`, über `docker exec … cat`): Mittel in Prozent eines Kerns;
- je Datenbank die Transaktionen, geschriebenen und gelesenen Zeilen (`pg_stat_database`) und die Tabellen, in die
  geschrieben wird (`pg_stat_user_tables`). Nur Statistik, keine Inhalte, nur lesend.
- mit --werkzeug: ruft das Werkzeug der App so auf wie der Ausführer auf dem Server (`liste --json` jede Minute,
  `kennzahlen --alle` alle 5 Minuten, das erste Mal gleich zu Beginn). Was es in den Containern startet, zählt bei
  deren CPU mit; seine eigene CPU-Zeit (auf dem Rechner) steht als „Werkzeug“.
Am Ende Werte je Minute und Befunde über den Grenzen unten; Exit 1 bei Befund. Lokal gegen die laufende App
(Demo oder Entwicklung) – ein Leerlauf auf dem eigenen Rechner zeigt dieselben Schleifen wie auf dem Server.

  python3 gemeinsam/db/leerlauf.py --container '^gs-demo-' --db 'docker exec -i gs-demo-db-1 psql -U gschafft -d gschafft'
  python3 gemeinsam/db/leerlauf.py --container '^gs-' --werkzeug .lokal-server/deploy/gs --sekunden 300
  python3 gemeinsam/db/leerlauf.py --container '^fene-admin-' --sekunden 300
Ohne --db: `docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'` im aktuellen Ordner.
--db mehrmals für mehrere Datenbanken. Die eigenen Abfragen der Probe (zwei Transaktionen je Messung) zieht sie ab.
Nur Standardbibliothek. Anlass: Lastprüfung 13.12.2026 (Abfragen jede Sekunde mit Schreiben; Python-Start in jedem
Container jede Minute, nur um die Version zu lesen).
"""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
import time

# Grenzen je Minute im Leerlauf (ohne Benutzer); darüber ist etwas zu oft oder zu teuer
GRENZE = {
    "cpu_pct": 2.0,  # Mittel je Container in Prozent eines Kerns
    "xact": 60,  # Transaktionen je Minute und Datenbank (eine je Sekunde)
    "schreiben": 30,  # geschriebene Zeilen je Minute und Datenbank (eingefügt, geändert, gelöscht)
    "lesen": 100_000,  # gelesene Zeilen je Minute und Datenbank
    "werkzeug_pct": 1.0,  # Werkzeug der App, so oft aufgerufen wie vom Ausführer (eigene CPU auf dem Rechner)
}
TAKT = (("liste", "--json", 60), ("kennzahlen", "--alle", 300))  # wie der Ausführer (HEARTBEAT_S, FIGURES_S)
EIGENE_XACT = 2  # die Probe selbst: eine Abfrage je Messung, psql mit BEGIN READ ONLY … COMMIT

SQL = """\\set QUIET on
\\pset format unaligned
\\pset tuples_only on
\\pset fieldsep '\\t'
BEGIN READ ONLY;
SELECT 'db', xact_commit + xact_rollback, tup_inserted + tup_updated + tup_deleted, tup_returned + tup_fetched
FROM pg_stat_database WHERE datname = current_database();
SELECT 'tab', relname, n_tup_ins + n_tup_upd + n_tup_del FROM pg_stat_user_tables;
COMMIT;
"""


def _run(cmd: list[str], stdin: str = "") -> str:
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=60, check=False)  # noqa: S603 – Aufruf
    if r.returncode != 0:
        raise RuntimeError(f"{shlex.join(cmd)}: {r.stderr.strip()[-300:]}")
    return r.stdout


def containers(pattern: str) -> list[str]:
    names = _run(["docker", "ps", "--format", "{{.Names}}"]).split()
    return sorted(n for n in names if re.search(pattern, n))


def cpu_usec(name: str) -> int | None:
    """Verbrauchte CPU-Zeit des Containers in Mikrosekunden (cgroup v2), None wenn nicht lesbar."""
    try:
        out = _run(["docker", "exec", name, "cat", "/sys/fs/cgroup/cpu.stat"])
    except (RuntimeError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"^usage_usec (\d+)$", out, re.M)
    return int(m.group(1)) if m else None


def db_stand(cmd: list[str]) -> dict:
    """Zähler einer Datenbank: {'xact', 'schreiben', 'lesen', 'tabellen': {name: geschriebene Zeilen}}."""
    out = {"tabellen": {}}
    for line in _run(cmd, SQL).splitlines():
        f = line.split("\t")
        if f[0] == "db" and len(f) == 4:
            out |= {"xact": int(f[1]), "schreiben": int(f[2]), "lesen": int(f[3])}
        elif f[0] == "tab" and len(f) == 3:
            out["tabellen"][f[1]] = int(f[2])
    if "xact" not in out:
        raise RuntimeError(f"{shlex.join(cmd)}: keine Statistik (pg_stat_database)")
    return out


def befunde(cpu: dict[str, float], dbs: dict[str, dict], minuten: float, werkzeug: float | None = None) -> list[str]:
    """Befunde aus gemessenen Unterschieden: `cpu` Name → Prozent eines Kerns, `dbs` Name → Unterschiede,
    `werkzeug` eigene CPU des Werkzeugs in Prozent eines Kerns (None: nicht aufgerufen)."""
    out = []
    if werkzeug is not None and werkzeug > GRENZE["werkzeug_pct"]:
        out.append(
            f"Werkzeug: im Mittel {werkzeug:.1f} % eines Kerns für liste/kennzahlen (Grenze {GRENZE['werkzeug_pct']} %)"
        )
    for name, pct in sorted(cpu.items()):
        if pct > GRENZE["cpu_pct"]:
            out.append(
                f"Container {name}: im Mittel {pct:.1f} % eines Kerns ohne Benutzer (Grenze {GRENZE['cpu_pct']} %)"
            )
    for name, d in dbs.items():
        xact = max(0, d["xact"] - EIGENE_XACT) / minuten
        for key, val, text in (("xact", xact, "Transaktionen"), ("schreiben", d["schreiben"] / minuten,
                               "geschriebene Zeilen"), ("lesen", d["lesen"] / minuten, "gelesene Zeilen")):  # fmt: skip
            if val > GRENZE[key]:
                top = ", ".join(f"{t} {n}" for t, n in sorted(d["tabellen"].items(), key=lambda x: -x[1])[:3] if n)
                extra = f" (geschrieben: {top})" if key == "schreiben" and top else ""
                out.append(f"Datenbank {name}: {val:.0f} {text} je Minute ohne Benutzer (Grenze {GRENZE[key]}){extra}")
    return out


def unterschied(a: dict, b: dict) -> dict:
    return {"xact": b["xact"] - a["xact"], "schreiben": b["schreiben"] - a["schreiben"], "lesen": b["lesen"] - a["lesen"],
            "tabellen": {t: n - a["tabellen"].get(t, 0) for t, n in b["tabellen"].items()}}  # fmt: skip


def ausfuehrer(werkzeug: str, ende: float) -> tuple[float, list[str]]:
    """Ruft das Werkzeug bis `ende` im Takt des Ausführers auf; gibt seine CPU-Sekunden und Fehler zurück."""
    import resource

    fehler: list[str] = []
    naechst = {cmd: time.monotonic() for cmd, _, _ in TAKT}
    vorher = resource.getrusage(resource.RUSAGE_CHILDREN)
    while time.monotonic() < ende:
        for cmd, arg, takt in TAKT:
            if time.monotonic() >= naechst[cmd]:
                naechst[cmd] += takt
                args = [werkzeug, cmd, arg]
                r = subprocess.run(args, capture_output=True, text=True, timeout=300, check=False)  # noqa: S603 – Werkzeug

                if r.returncode != 0:
                    fehler.append(f"{cmd}: Exit {r.returncode} {r.stderr.strip()[-200:]}")
        time.sleep(max(0.0, min(1.0, ende - time.monotonic())))
    nachher = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (nachher.ru_utime + nachher.ru_stime) - (vorher.ru_utime + vorher.ru_stime)
    return cpu, fehler


def main() -> int:
    p = argparse.ArgumentParser(description="Leerlauf-Probe: CPU und Datenbank einer unbenutzten Instanz")
    p.add_argument("--container", default="", help="regulärer Ausdruck für die Container-Namen (leer: keine)")
    p.add_argument("--db", action="append", default=[], help="Befehl, der SQL von stdin an psql gibt (mehrmals)")
    p.add_argument("--sekunden", type=int, default=180)
    p.add_argument("--werkzeug", default="", help="Werkzeug der App, z. B. deploy/pn: im Takt des Ausführers aufrufen")
    a = p.parse_args()
    dbcmds = [shlex.split(c) for c in a.db] or [
        ["docker", "compose", "exec", "-T", "db", "sh", "-c", 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"']
    ]
    names = containers(a.container) if a.container else []
    if a.container and not names:
        print(f"leerlauf: kein laufender Container passt zu {a.container!r}", file=sys.stderr)
        return 2
    start_cpu = {n: cpu_usec(n) for n in names}
    start_db = {shlex.join(c): db_stand(c) for c in dbcmds}
    t0 = time.monotonic()
    print(f"Leerlauf-Probe: {a.sekunden} s, nichts benutzen …", flush=True)
    werkzeug_pct, fehler = None, []
    if a.werkzeug:
        cpu_s, fehler = ausfuehrer(a.werkzeug, t0 + a.sekunden)
        werkzeug_pct = cpu_s / a.sekunden * 100
    else:
        time.sleep(a.sekunden)
    dt = time.monotonic() - t0
    cpu, neu = {}, []
    for n in names:
        end = cpu_usec(n)
        if start_cpu[n] is not None and end is not None:
            if end < start_cpu[n]:
                neu.append(n)  # Zähler kleiner: Container während der Messung neu gestartet
            else:
                cpu[n] = (end - start_cpu[n]) / 1e6 / dt * 100
    dbs = {k: unterschied(v, db_stand(shlex.split(k))) for k, v in start_db.items()}
    minuten = dt / 60
    for n in names:
        print(f"  Container {n}: " + (f"{cpu[n]:.2f} % eines Kerns" if n in cpu else "CPU nicht messbar"))
    for k, d in dbs.items():
        print(f"  Datenbank {k}: je Minute {max(0, d['xact'] - EIGENE_XACT) / minuten:.0f} Transaktionen, "
              f"{d['schreiben'] / minuten:.0f} geschrieben, {d['lesen'] / minuten:.0f} gelesen")  # fmt: skip
    if werkzeug_pct is not None:
        print(
            f"  Werkzeug {a.werkzeug}: {werkzeug_pct:.2f} % eines Kerns (liste jede Minute, kennzahlen alle 5 Minuten)"
        )
    for f in fehler[:3]:
        print(f"  Werkzeug-Fehler: {f}")
    if neu:
        print(
            f"leerlauf: neu gestartet während der Messung: {', '.join(neu)} – ungültig, bitte wiederholen",
            file=sys.stderr,
        )
        return 2
    found = befunde(cpu, dbs, minuten, werkzeug_pct)
    for f in found:
        print(f"BEFUND {f}")
    print(f"Leerlauf: {len(found)} Befund(e)" if found else "Leerlauf: 0 Befunde")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
