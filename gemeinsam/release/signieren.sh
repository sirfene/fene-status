#!/bin/sh
# Hochgeladenes Image signieren (E39), im Release-Ablauf nach dem Push, Job mit „permissions: id-token: write“:
#   gemeinsam/release/signieren.sh <image:tag> …
# Keyless: das Zertifikat bezeugt Repo, Ablauf und Branch (GitHub Actions); kein Schlüssel, kein Secret.
# Signiert wird der Digest, nicht der Tag. Prüfen auf dem Server: gemeinsam/release/signatur-pruefen.sh
# Fassung 33: jedes Image samt Digest kommt nach $FENE_DIGESTS (Vorgabe $RUNNER_TEMP/fene-digests); tag-setzen.sh
# schreibt sie in den Tag, tools/freigeben.sh liest sie dort und der Betreiber signiert sie mit (E52).
set -eu
digests="${FENE_DIGESTS:-${RUNNER_TEMP:-/tmp}/fene-digests}"
[ $# -gt 0 ] || { echo "Aufruf: signieren.sh <image:tag> …" >&2; exit 2; }
cosign="${COSIGN:-$RUNNER_TEMP/cosign}"
[ -x "$cosign" ] || "$(dirname "$0")/cosign-holen.sh" "$cosign"
for img in "$@"; do
  digest=$(docker buildx imagetools inspect "$img" --format '{{.Manifest.Digest}}')
  echo "$digest" | grep -Eq '^sha256:[0-9a-f]{64}$' || { echo "Kein Digest für $img" >&2; exit 1; }
  # sigstore (Rekor) antwortet bei Störungen zeitweise mit 500: bis zu dreimal, mit Pause (11.12.2026, Release 1.32.0)
  n=1
  until "$cosign" sign --yes "${img%:*}@$digest"; do
    [ "$n" -lt "${SIGN_VERSUCHE:-3}" ] || { echo "Signieren von $img gescheitert (${n} Versuche) – status.sigstore.dev" >&2; exit 1; }
    n=$((n + 1)); echo "Signieren gescheitert, neuer Versuch $n in ${SIGN_PAUSE:-60} s …" >&2; sleep "${SIGN_PAUSE:-60}"
  done
  echo "${img%:*}@$digest" >> "$digests"
done
