#!/usr/bin/env bash
# Data for Speaker phases M and G (not stored in git). Re-run in a fresh sandbox. Needs the hosts in
# devices/speaker/research/notes/access.md allowed. Default locations are what the scripts expect:
#   /home/claude/data/{nus,nus_wav,gts,ruthven,mainka}   (env NUS_DIR, NUS_WAV, GTS_DIR, RUTHVEN_DIR override)
#   devices/speaker/prototype/refs/vocalset/...          (VocalSet row lines + scales)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D=/home/claude/data; mkdir -p $D/nus $D/nus_wav $D/gts $D/ruthven $D/mainka
cd "$ROOT"
pip install --break-system-packages -q numba praat-parselmouth pydicom openpyxl scipy matplotlib cmudict trimesh shapely rtree scikit-fmm faster-whisper

python3 - <<'PY'
import os, sys, json, urllib.request, urllib.parse, concurrent.futures as cf
sys.path.insert(0, 'tools')
from remote_zip import open_zip
D = '/home/claude/data'
# 1. NUS-48E (Zenodo 19595152): all phone-label txt files + one sung and one read wav per singer
z = open_zip('https://zenodo.org/records/19595152/files/nus-smc-corpus_48.zip?download=1')
seen = set()
for i in z.infolist():
    p = i.filename.split('/')
    if i.filename.endswith('.txt'):
        open(f'{D}/nus/' + '_'.join(p[1:]), 'wb').write(z.read(i))
    elif i.filename.endswith('.wav') and (p[1], p[2]) not in seen:
        seen.add((p[1], p[2])); open(f'{D}/nus_wav/{p[1]}_{p[2]}_{p[3]}', 'wb').write(z.read(i))
print('nus done')
# 2. VocalSet 1.1 (Zenodo 1203819): row (straight + spoken), female scales straight, male scales straight
z = open_zip('https://zenodo.org/records/1203819/files/VocalSet11.zip?download=1')
R = 'devices/speaker/prototype/refs/vocalset'
for i in z.infolist():
    f = i.filename
    # long_tones (male, /a/): the gate's LT check reads them (added R28, 2026-11-08; the gate reported "LT failed to run")
    if f.endswith('.wav') and ('_row_straight' in f or '_row_spoken' in f or '/scales/straight/' in f
                               or ('/male' in f and '/long_tones/straight/' in f and f.endswith('_a.wav'))):
        out = os.path.join(R, f.replace('FULL/', ''))
        if not os.path.exists(out):
            os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(z.read(i))
print('vocalset done')
# 3. GTSinger English TextGrids (huggingface GTSinger/GTSinger; CC BY-NC-SA 4.0, statistics only)
H = 'https://huggingface.co/api/datasets/GTSinger/GTSinger/tree/main/'
Rr = 'https://huggingface.co/datasets/GTSinger/GTSinger/resolve/main/'
files = []
for s in ['EN-Alto-1', 'EN-Alto-2', 'EN-Tenor-1']:
    url = H + urllib.parse.quote('English/' + s) + '?recursive=true'
    while url:
        r = urllib.request.urlopen(url); items = json.load(r)
        files += [x['path'] for x in items if x['path'].endswith('.TextGrid')
                  and ('/Control_Group/' in x['path'] or '/Paired_Speech_Group/' in x['path'])]
        link = r.headers.get('Link', ''); url = link.split('<')[1].split('>')[0] if 'rel="next"' in link else None
def get(p):
    out = f'{D}/gts/' + p.replace('English/', '').replace('/', '__')
    if not os.path.exists(out): open(out, 'wb').write(urllib.request.urlopen(Rr + urllib.parse.quote(p)).read())
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(get, files))
print('gts done', len(files))
PY

# 4. Ruthven et al. 2023 rt-MRI + hand masks (Zenodo 10046815, CC BY 4.0)
curl -sL -o $D/ruthven/data.zip "https://zenodo.org/records/10046815/files/data.zip?download=1" && (cd $D/ruthven && unzip -oq data.zip)
# 5. Mainka et al. 2015 singer MRI (Zenodo 4954817, CC0): 13 subjects
for n in $(seq 1 13); do
  curl -sL -o "$D/mainka/s$n.zip" "https://zenodo.org/records/4954817/files/MRI%20subject%20$n.zip?download=1"
  (cd $D/mainka && unzip -oq "s$n.zip")
done
# 6. Dresden Vocal Tract Dataset (Birkholz et al. 2020, CC0, 1.1 GB zip -> 1.9 GB): figshare article 11897187; the download
#    redirects to s3-eu-west-1.amazonaws.com (see research/notes/access.md). Used by g_dvtd.py (DVTD_DIR).
mkdir -p $D/dvtd
if [ ! -d $D/dvtd/subject-1 ]; then
  curl -sL --retry 3 -o $D/dvtd/dvtd.zip https://ndownloader.figshare.com/files/22817429 && (cd $D/dvtd && unzip -oq dvtd.zip && rm dvtd.zip)
fi
# 7. Whisper small.en (faster-whisper, int8) for the word judge (judge_words.py, WHISPER_DIR): huggingface + its storage
#    hosts cas-bridge.xethub.hf.co, cas-server.xethub.hf.co, us.aws.cdn.hf.co (research/notes/access.md)
python3 -c "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8', download_root='$D/whisper')"
echo "all done"
