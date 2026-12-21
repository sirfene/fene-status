#!/bin/sh
# Signatur eines Images vor dem Start prüfen (E39), im Werkzeug der App vor „docker compose up“:
#   gemeinsam/release/signatur-pruefen.sh <repo> <image:tag> …     z. B. pultnachbar ghcr.io/sirfene/pultnachbar-api:2.80.0
# Gültig nur, wenn der Release-Ablauf von github.com/sirfene/<repo> auf main das Image signiert hat.
# Exit 0 gültig; 1 ungültig oder nicht signiert; 3 cosign fehlt und ließ sich nicht holen.
# Fehlt cosign, holt es das Skript ab Fassung 7 selbst in die feste Fassung mit Prüfsumme (cosign-holen.sh daneben
# oder vom Ausführer), ohne sudo nach ~/.local/share/fene/cosign – sonst installierte die erste App auf einem neuen
# Server ohne Signaturprüfung (Generalprobe 11.12.2026).
# Braucht Netz zu ghcr.io und zu Sigstore (rekor.sigstore.dev, tuf-repo-cdn.sigstore.dev).
# Fassung 33: Steht FENE_RELEASE_IMAGES (vom Ausführer ab 2.3.0, aus der Release-Signatur des Betreibers, E52), muss
# jedes Image genau mit dem dort genannten Digest kommen – eine neu gebaute gleiche Version wird abgelehnt (Exit 1).
# Fassung 53 (Sicherheits-Review 21.12.2026): Steht FENE_RELEASE_IMAGES, ist ein fehlendes cosign Exit 1, nicht 3 –
# sonst entfiel der Vergleich mit dem Digest des Betreibers still. Je Image eine Zeile „Geprüft: <name>@<digest>“:
# Das Werkzeug holt danach genau diesen Digest bzw. vergleicht nach dem Pull (`docker image inspect` → RepoDigests),
# sonst könnte jemand den Tag zwischen Prüfung und Pull umsetzen.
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
    echo "cosign fehlt auf dem Server und ließ sich nicht holen (sudo sh $holen /usr/local/bin/cosign)" >&2
    [ -z "${FENE_RELEASE_IMAGES:-}" ] || { echo "Release-Signatur des Betreibers verlangt: ohne cosign kein Update" >&2; exit 1; }
    exit 3
  fi
fi
export TUF_ROOT="${TUF_ROOT:-${XDG_CACHE_HOME:-$HOME/.cache}/sigstore}"
log=$(mktemp)
trap 'rm -f "$log"' EXIT
for img in "$@"; do
  if ! aus=$("$cosign" verify --certificate-oidc-issuer "$FENE_OIDC_ISSUER" \
      --certificate-identity-regexp "^https://github\.com/sirfene/$repo/\.github/workflows/[A-Za-z0-9_.-]+@refs/heads/main$" \
      "$img" 2>"$log"); then
    echo "Signatur ungültig oder fehlt: $img" >&2; tail -3 "$log" >&2
    exit 1
  fi
  digest=$(printf '%s' "$aus" | grep -Eo '"docker-manifest-digest":"sha256:[0-9a-f]{64}"' | head -1 | cut -d'"' -f4)
  [ -n "$digest" ] || { echo "Signatur ohne Digest: $img" >&2; exit 1; }
  if [ -n "${FENE_RELEASE_IMAGES:-}" ]; then
    case " $FENE_RELEASE_IMAGES " in
      *" ${img%:*}@$digest "*) echo "Digest wie vom Betreiber signiert: ${img%:*}@$digest" ;;
      *) echo "Image ${img%:*} hat Digest $digest, der Betreiber hat einen anderen signiert (E52)" >&2; exit 1 ;;
    esac
  fi
  echo "Signatur gültig: $img"
  echo "Geprüft: ${img%:*}@$digest"
done
