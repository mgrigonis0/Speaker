"""Fetch every NUS-48E wav (12 singers x sing/read x 4 songs) into $NUS_WAV (default /home/claude/data/nus_wav).

tools/fetch_phase_data.sh keeps only one sung and one read wav per singer (enough for the duration labels, too few tokens
for consonant spectra). The consonant reference (prototype/m4_consonant_reference.py) uses all of them.
Files already present are skipped. Names: <SINGER>_<sing|read>_<song>.wav, matching the label files in $NUS_DIR.
Zip layout (as in fetch_phase_data.sh): <root>/<singer>/<sing|read>/<song>.wav."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from remote_zip import open_zip

OUT = os.environ.get('NUS_WAV', '/home/claude/data/nus_wav')
os.makedirs(OUT, exist_ok=True)
z = open_zip('https://zenodo.org/records/19595152/files/nus-smc-corpus_48.zip?download=1')
n_new = 0
for i in z.infolist():
    if not i.filename.endswith('.wav'):
        continue
    p = i.filename.split('/')
    out = os.path.join(OUT, '%s_%s_%s' % (p[1], p[2], p[3]))
    if os.path.exists(out):
        continue
    with open(out + '.part', 'wb') as f:
        f.write(z.read(i))
    os.replace(out + '.part', out)
    n_new += 1
    print('got', os.path.basename(out), flush=True)
print('done, new files:', n_new, 'total:', len(os.listdir(OUT)))
