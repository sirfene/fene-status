#!/bin/sh
# Zwischenspeicher der Paketverwaltung im Image (Vorschlag Pultnachbar, Fassung 6; stack.md Vorgabe 10):
#   gemeinsam/release/zwischenspeicher.sh <image:tag>     ruft luecken.sh vor der Lückenprüfung auf
#   gemeinsam/release/zwischenspeicher.sh - < liste.tar   (Gegenprobe ohne Docker)
# Scheitert (Exit 1), wenn im Image ~/.cache/uv, ~/.cache/pip oder ~/.npm liegt (unter /root oder /home/*):
# das Image wird nur größer, und die Lückenprüfung findet jede Bibliothek doppelt. Abhilfe: UV_NO_CACHE=1,
# pip --no-cache-dir, npm ci nur in der Baustufe.
set -eu
img="${1:?Aufruf: zwischenspeicher.sh <image:tag> | -}"
muster='^(\./)?(root|home/[^/]+)/(\.cache/(uv|pip)|\.npm)(/|$)'
if [ "$img" = - ]; then
  funde=$(tar -t | grep -E "$muster" | sed -E 's#^(\./)?##; s#^((root|home/[^/]+)/(\.cache/[^/]+|\.npm)).*#/\1#' | sort -u) || true
else
  cid=$(docker create "$img" true)
  trap 'docker rm "$cid" >/dev/null' EXIT
  funde=$(docker export "$cid" | tar -t | grep -E "$muster" | sed -E 's#^(\./)?##; s#^((root|home/[^/]+)/(\.cache/[^/]+|\.npm)).*#/\1#' | sort -u) || true
fi
if [ -n "$funde" ]; then
  echo "Zwischenspeicher der Paketverwaltung im Image ${img}:" >&2
  echo "$funde" | sed 's/^/  /' >&2
  echo "Abhilfe: UV_NO_CACHE=1, pip --no-cache-dir, npm ci nur in der Baustufe (stack.md, Vorgabe 10)." >&2
  exit 1
fi
