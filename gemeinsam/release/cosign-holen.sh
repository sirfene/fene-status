#!/bin/sh
# cosign in der festen Fassung aus werkzeuge.env holen und gegen die Prüfsumme prüfen (E39).
#   gemeinsam/release/cosign-holen.sh <ziel>        z. B. "$RUNNER_TEMP/cosign" (CI) oder /usr/local/bin/cosign (Server, root)
# Ohne passende Prüfsumme wird nichts installiert. Läuft auch mit BusyBox (Alpine): ohne --quiet (Hinweis Pultnachbar).
set -eu
ziel="${1:?Aufruf: cosign-holen.sh <ziel>}"
. "$(dirname "$0")/werkzeuge.env"
case "$(uname -m)" in
  x86_64|amd64) arch=amd64; sum=$COSIGN_SHA256_AMD64 ;;
  aarch64|arm64) arch=arm64; sum=$COSIGN_SHA256_ARM64 ;;
  *) echo "Unbekannte Architektur $(uname -m)" >&2; exit 1 ;;
esac
if [ -x "$ziel" ] && "$ziel" version 2>/dev/null | grep -q "v$COSIGN_VERSION"; then
  echo "cosign $COSIGN_VERSION ist schon da: $ziel"; exit 0
fi
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsSL -o "$tmp/cosign" "https://github.com/sigstore/cosign/releases/download/v$COSIGN_VERSION/cosign-linux-$arch"
echo "$sum  $tmp/cosign" | sha256sum -c - >/dev/null || { echo "Prüfsumme von cosign falsch – nichts installiert." >&2; exit 1; }
install -m 755 "$tmp/cosign" "$ziel"
echo "cosign $COSIGN_VERSION installiert: $ziel"
