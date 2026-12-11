#!/bin/sh
# Signatur eines Images vor dem Start prüfen (E39), im Werkzeug der App vor „docker compose up“:
#   gemeinsam/release/signatur-pruefen.sh <repo> <image:tag> …     z. B. pultnachbar ghcr.io/sirfene/pultnachbar-api:2.80.0
# Gültig nur, wenn der Release-Ablauf von github.com/sirfene/<repo> auf main das Image signiert hat.
# Exit 0 gültig; 1 ungültig oder nicht signiert; 3 cosign fehlt und ließ sich nicht holen.
# Fehlt cosign, holt es das Skript ab Fassung 7 selbst in die feste Fassung mit Prüfsumme (cosign-holen.sh daneben
# oder vom Ausführer), ohne sudo nach ~/.local/share/fene/cosign – sonst installierte die erste App auf einem neuen
# Server ohne Signaturprüfung (Generalprobe 11.12.2026).
# Braucht Netz zu ghcr.io und zu Sigstore (rekor.sigstore.dev, tuf-repo-cdn.sigstore.dev).
set -eu
repo="${1:?Aufruf: signatur-pruefen.sh <repo> <image:tag> …}"; shift
echo "$repo" | grep -Eq '^[a-z0-9][a-z0-9-]{0,60}$' || { echo "Ungültiges Repo" >&2; exit 2; }
. "$(dirname "$0")/werkzeuge.env"
eigen="${XDG_DATA_HOME:-$HOME/.local/share}/fene/cosign"
cosign=$(command -v cosign || true)
[ -n "$cosign" ] || { [ -x "$eigen" ] && cosign=$eigen; } || true
if [ -z "$cosign" ]; then
  # Pfad aus dem eigenen Ordner (auf dem Server liegt das Skript neben dem Werkzeug, nicht unter gemeinsam/release)
  holen="$(cd "$(dirname "$0")" && pwd)/cosign-holen.sh"
  [ -f "$holen" ] || holen=/opt/fene-ausfuehrer/cosign-holen.sh
  if [ -f "$holen" ] && mkdir -p "$(dirname "$eigen")" && sh "$holen" "$eigen" >&2; then
    cosign=$eigen
  else
    echo "cosign fehlt auf dem Server und ließ sich nicht holen (sudo sh $holen /usr/local/bin/cosign)" >&2; exit 3
  fi
fi
export TUF_ROOT="${TUF_ROOT:-${XDG_CACHE_HOME:-$HOME/.cache}/sigstore}"
for img in "$@"; do
  if ! "$cosign" verify --certificate-oidc-issuer "$FENE_OIDC_ISSUER" \
      --certificate-identity-regexp "^https://github\.com/sirfene/$repo/\.github/workflows/[A-Za-z0-9_.-]+@refs/heads/main$" \
      "$img" >/dev/null 2>"${TMPDIR:-/tmp}/fene-cosign.$$"; then
    echo "Signatur ungültig oder fehlt: $img" >&2; tail -3 "${TMPDIR:-/tmp}/fene-cosign.$$" >&2; rm -f "${TMPDIR:-/tmp}/fene-cosign.$$"
    exit 1
  fi
  rm -f "${TMPDIR:-/tmp}/fene-cosign.$$"
  echo "Signatur gültig: $img"
done
