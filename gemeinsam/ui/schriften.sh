#!/bin/sh
# Gemeinsame Teile (E36): breite Systemschrift im Playwright-Container (als root, vor der Prüfung), z. B.
#   docker run --ulimit core=0 --shm-size=1g … -v "$PWD/gemeinsam/ui":/gemeinsam-ui:ro mcr.microsoft.com/playwright/python:… \
#     sh -c "sh /gemeinsam-ui/schriften.sh && python ui-pruefung.py"
# Bricht ab, wenn system-ui danach nicht DejaVu Sans ist (sonst prüfte die Prüfung zu wohlwollend).
set -eu
apt-get -qq update >/dev/null && apt-get -qq install -y fonts-dejavu-core >/dev/null 2>&1
cp "$(dirname "$0")/schriften.conf" /etc/fonts/local.conf
fc-cache -f >/dev/null 2>&1 || true
fc-match system-ui | grep -q DejaVu || { echo "schriften.sh: system-ui ist nicht DejaVu Sans" >&2; exit 1; }
