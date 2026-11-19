#!/usr/bin/env bash
# Speaker: one command to make a fresh container ready for the bench (stage 0, 2026-11-10).
#   tools/setup.sh          packages + NUS labels + the bench's wavs first, then every NUS wav
#   tools/setup.sh quick    packages + NUS labels + only the wavs the human bench needs (8 sung files)
# Data goes to /home/claude/data (not in git; licences: research/DATA.md). Safe to re-run: present files are skipped.
# The older reference sets (VocalSet, GTSinger, MRI, Whisper) are not needed for the bench: tools/fetch_phase_data.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D=/home/claude/data; mkdir -p $D/nus $D/nus_wav $D/hf
cd "$ROOT"
pip install --break-system-packages -q numba scipy matplotlib cmudict praat-parselmouth openpyxl
# Ruthven rtMRI masks (Zenodo 10046815): the tract geometry (g_anatomy / g_tract) and so the gate read them (added 2026-11-11:
# the gate failed in a fresh container without them)
mkdir -p $D/ruthven
[ -d $D/ruthven/data ] || (curl -sSL --retry 3 -o $D/ruthven/data.zip "https://zenodo.org/records/10046815/files/data.zip?download=1" && cd $D/ruthven && unzip -oq data.zip && rm -rf data.zip __MACOSX)
python3 - "${1:-all}" <<'PY'
import os, sys
sys.path.insert(0, 'tools')
from remote_zip import open_zip
D = '/home/claude/data'; mode = sys.argv[1]
z = open_zip('https://zenodo.org/records/19595152/files/nus-smc-corpus_48.zip?download=1')
BENCH = {('JLEE', '05'), ('VKOW', '05'), ('JLEE', '11'), ('VKOW', '11'), ('JLEE', '15'), ('JTAN', '15'), ('JTAN', '20'), ('VKOW', '20')}
wavs = []
for i in z.infolist():
    p = i.filename.split('/')
    if i.filename.endswith('.txt'):
        out = f'{D}/nus/' + '_'.join(p[1:])
        if not os.path.exists(out): open(out, 'wb').write(z.read(i))
    elif i.filename.endswith('.wav'):
        first = p[2] == 'sing' and (p[1], p[3][:2]) in BENCH
        wavs.append((0 if first else (1 if p[2] == 'sing' else 2), i, f'{D}/nus_wav/{p[1]}_{p[2]}_{p[3]}'))
print('labels done', flush=True)
for pri, i, out in sorted(wavs, key=lambda w: (w[0], w[2])):
    if mode == 'quick' and pri > 0: break
    if os.path.exists(out): continue
    open(out + '.part', 'wb').write(z.read(i)); os.replace(out + '.part', out)
    print('got', os.path.basename(out), flush=True)
    if pri == 0 and not any(not os.path.exists(o) for q, _, o in wavs if q == 0): print('bench wavs done', flush=True)
print('wavs done', flush=True)
PY
# the phone recognizer (human bench): PyPI wheels (the pytorch.org index is closed here); weights download on first use
pip install --break-system-packages -q torch transformers
# the word library (d23-d27 word comparisons, ~3 GB: LibriSpeech + MFA, GTSinger English) and its index: tools/setup.sh library
if [ "${1:-}" = "library" ]; then
  pip install --break-system-packages -q pyarrow soundfile trimesh networkx
  bash "$ROOT/tools/fetch_word_library.sh"
  (cd "$ROOT/devices/speaker/prototype" && python3 refs.py index)
fi
echo "setup done"
