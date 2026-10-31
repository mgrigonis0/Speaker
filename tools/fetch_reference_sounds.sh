#!/usr/bin/env bash
# Downloads the real singing clips used by devices/speaker/prototype/analyze.py.
# Source: MTG sms-tools teaching sounds (AGPL-3.0 repo; sounds/LICENSE there), from the last
# commit that still contained the sounds/ folder. They are not stored in this repo.
set -euo pipefail
COMMIT=7d1d2c704336e0fec7ddcec75996dfbe53e35226
DEST="$(cd "$(dirname "$0")/.." && pwd)/devices/speaker/prototype/real"
mkdir -p "$DEST"
for f in vignesh.wav singing-female.wav soprano-E4.wav speech-male.wav; do
  curl -sSfL -o "$DEST/$f" "https://raw.githubusercontent.com/MTG/sms-tools/$COMMIT/sounds/$f"
  echo "fetched $f"
done
