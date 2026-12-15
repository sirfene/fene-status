#!/bin/sh
# Gegenprobe der gemeinsamen UI-Regeln (E36), vom Repo aus: gemeinsam/ui/probe.sh
# Erwartet „0 Abweichungen“. Braucht nur Docker, keine laufende Entwicklung.
set -eu
cd "$(dirname "$0")"
docker run --rm --ulimit core=0 -v "$PWD":/w -w /w mcr.microsoft.com/playwright/python:v1.49.0-jammy \
  sh -c "sh schriften.sh && pip install -q playwright==1.49.0 2>/dev/null; python probe.py"
