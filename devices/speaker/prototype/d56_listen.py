"""d56: listening files, men: A today (D53K) | B the cluster overlap kept (D56S) | C B + the glottal noise share below
the turbulence threshold (V2_GJGATE=1200 V2_GJSUB=0.5: cleaner voice, but bare t/k bursts, not kept). Plus a held ah.
    python3 d56_listen.py  -> renders/listen_d56/<line>_men_A_B_C.mp3"""
import os, sys, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d56'); os.makedirs(OUT, exist_ok=True)
VER = {'A': 'D53K', 'B': 'D56S', 'C': 'D56C'}
LINES = {'itsfleece': 'm0', 'sweetswans': 'sw', 'sells': 'sells', 'moon': 'moon', 'oldmacdonald': 'm2', 'home': 'm5'}
def rd(fn):
    sr, y = wavfile.read(fn); y = y.astype(float); y = y.mean(1) if y.ndim > 1 else y; return sr, y / (np.abs(y).max() + 1e-9) * 0.89
def write(name, files):
    parts = []
    for f in files:
        sr, y = rd(f); parts += [y, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, name + '.wav'); wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w); print('wrote', name + '.mp3')
for ln, k in LINES.items():
    write('%s_men_A_B_C' % ln, [os.path.join(HERE, '..', 'renders', 'asr', v, k + '.wav') for v in VER.values()])
if len(sys.argv) > 1: write('ah_held_A_B_C', [os.path.join(sys.argv[1], 'd56_ah_%s.wav' % t) for t in 'ABC'])
