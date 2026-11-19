#!/bin/sh
# The word library (DATA.md D3 + D17): GTSinger English and LibriSpeech with MFA alignments, then the unified index.
# ~3 GB. NUS (D1) comes from fetch_phase_data.sh + fetch_nus_all_wavs.py. Then: python3 devices/speaker/prototype/refs.py index
set -e
D=/home/claude/data; mkdir -p $D/libri
for f in dev_clean-00000-of-00001 test_clean-00000-of-00001 train_clean_100-00000-of-00014 train_clean_100-00001-of-00014 \
         train_clean_100-00002-of-00014 train_clean_100-00003-of-00014; do
  [ -s $D/libri/$f.parquet ] || curl -sSL -o $D/libri/$f.parquet \
    https://huggingface.co/datasets/gilkeyio/librispeech-alignments/resolve/main/data/$f.parquet
done
pip install -q --break-system-packages pyarrow soundfile
# GTSinger English (all 2033 files): huggingface.co/datasets/GTSinger/GTSinger, folder English/ -> $D/gtsinger/English
python3 - <<'PY'
import json, os, re, urllib.request, urllib.parse
D = '/home/claude/data/gtsinger'
# the dataset's file list ('siblings') stops at 100000 entries and leaves out EN-Tenor-1 (2026-11-19): walk the paginated tree
url = 'https://huggingface.co/api/datasets/GTSinger/GTSinger/tree/main/English?recursive=true&expand=false'
files = []
while url:
    r = urllib.request.urlopen(url)
    files += [e['path'] for e in json.load(r) if e.get('type') == 'file']
    m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get('Link', '') or '')
    url = m.group(1) if m else None
print('GTSinger English files', len(files), flush=True)
for f in files:
    p = os.path.join(D, f)
    if os.path.exists(p): continue
    os.makedirs(os.path.dirname(p), exist_ok=True)
    urllib.request.urlretrieve('https://huggingface.co/datasets/GTSinger/GTSinger/resolve/main/' + urllib.parse.quote(f), p + '.part')
    os.replace(p + '.part', p)
PY
