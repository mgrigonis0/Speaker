#!/usr/bin/env bash
# Downloads the real singing clips used by devices/speaker/prototype/analyze.py, tube_tests.py, perf_analysis.py.
# Source: MTG sms-tools teaching sounds (AGPL-3.0 repo; sounds/LICENSE there), from the last
# commit that still contained the sounds/ folder. They are not stored in this repo.
# Tries raw.githubusercontent.com first; if that host is blocked (some sandboxes allow only git),
# falls back to a shallow, blob-filtered git fetch of just those files.
set -euo pipefail
COMMIT=7d1d2c704336e0fec7ddcec75996dfbe53e35226
FILES="vignesh.wav singing-female.wav soprano-E4.wav speech-male.wav"
DEST="$(cd "$(dirname "$0")/.." && pwd)/devices/speaker/prototype/real"
mkdir -p "$DEST"
raw() {
  for f in $FILES; do
    curl -sSfL -o "$DEST/$f" "https://raw.githubusercontent.com/MTG/sms-tools/$COMMIT/sounds/$f" || return 1
    echo "fetched $f"
  done
}
if raw; then exit 0; fi
echo "raw download failed; trying git"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git -C "$TMP" init -q
git -C "$TMP" remote add origin https://github.com/MTG/sms-tools
GIT_LFS_SKIP_SMUDGE=1 git -C "$TMP" fetch -q --depth 1 --filter=blob:none origin "$COMMIT"
git -C "$TMP" sparse-checkout set --no-cone $(for f in $FILES; do echo "sounds/$f"; done)
GIT_LFS_SKIP_SMUDGE=1 git -C "$TMP" checkout -q FETCH_HEAD
for f in $FILES; do cp "$TMP/sounds/$f" "$DEST/$f"; echo "fetched $f"; done
