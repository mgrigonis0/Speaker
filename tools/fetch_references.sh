#!/usr/bin/env bash
# Reference singing library for devices/speaker/prototype/ref_analysis.py (not stored in this repo).
#  - VocalSet 1.1 subset (Wilkins, Seetharaman, Wahl & Pardo 2018; CC BY 4.0; Zenodo record 1203819):
#    the files listed in tools/vocalset_selection.txt (~420 MB of the 2.1 GB zip), read with HTTP range
#    requests so the whole zip is never downloaded. Needs zenodo.org reachable.
#  - vocobox human-voice-dataset (MIT, github.com/vocobox/human-voice-dataset): one male singer, held notes D2-A4.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/devices/speaker/prototype/refs"
mkdir -p "$DEST/vocalset"
python3 - "$ROOT/tools/vocalset_selection.txt" "$DEST/vocalset" <<'PY'
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(sys.argv[1])))
from remote_zip import open_zip
z = open_zip('https://zenodo.org/records/1203819/files/VocalSet11.zip?download=1')
for p in open(sys.argv[1]).read().split():
    out = os.path.join(sys.argv[2], p.replace('FULL/', ''))
    if os.path.exists(out):
        continue
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with z.open(p) as f, open(out + '.part', 'wb') as g:
        g.write(f.read())
    os.rename(out + '.part', out)
print('vocalset done')
PY
if [ ! -d "$DEST/vocobox/.git" ]; then
  git -C "$DEST" init -q vocobox
  git -C "$DEST/vocobox" remote add origin https://github.com/vocobox/human-voice-dataset
fi
GIT_LFS_SKIP_SMUDGE=1 git -C "$DEST/vocobox" fetch -q --depth 1 --filter=blob:none origin HEAD
git -C "$DEST/vocobox" sparse-checkout set --no-cone 'data/voices/martin/notes/exports/mono/*' \
  'data/voices/martin/voyels/exports/mono/*' 'data/voices/martin/notes/sources/*.properties' README.md LICENSE
GIT_LFS_SKIP_SMUDGE=1 git -C "$DEST/vocobox" checkout -q FETCH_HEAD
echo "vocobox done"
