#!/bin/sh
# Gemeinsame Prüfungen wie in der CI (Linux, mit git), auch unter macOS. Im Repo der App aufrufen:
#   sh gemeinsam/pruefen/container.sh
# Eigene Datei, damit holen.sh immer den Befehl der gerade geholten Fassung meint (Hinweis PN/GS, Fassung 9).
# Auch in einem Git-Worktree (Fassung 38, Vorschlag Pultnachbar 17.12.2026): dort ist .git eine Datei, die auf das
# gemeinsame Git-Verzeichnis des Haupt-Repos zeigt; das wird unter demselben Pfad zusätzlich eingehängt (nur lesend).
set -eu
cd "$(git rev-parse --show-toplevel)"
gemein=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
set --
if [ "$gemein" != "$(pwd -P)/.git" ]; then
  set -- -v "$gemein:$gemein:ro"
  echo "Git-Worktree: hänge $gemein zusätzlich ein" >&2
fi
exec docker run --rm -v "$PWD":/r "$@" -w /r python:3.15-slim sh -c 'apt-get -qq update >/dev/null && DEBIAN_FRONTEND=noninteractive apt-get -qq install -y git >/dev/null && git config --global --add safe.directory "*" && python3 -m unittest discover -s gemeinsam/pruefen'
