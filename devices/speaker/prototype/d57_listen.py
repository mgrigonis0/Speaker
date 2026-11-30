"""d57: listening files, men: A today's default (D57A = d56's C) | B argv[1] (default D57R, the release noise onset 0.3 ms).
    python3 d57_listen.py D57G A_G   (the trained glottis)
    python3 d57_listen.py  -> renders/listen_d57/<line>_men_A_B.mp3"""
import os, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d57'); os.makedirs(OUT, exist_ok=True)
import sys
B = sys.argv[1] if len(sys.argv) > 1 else 'D57R'; SUF = sys.argv[2] if len(sys.argv) > 2 else 'A_B'
VER = {'A': 'D57A', 'B': B}
LINES = dict(a.split('=') for a in sys.argv[3].split(',')) if len(sys.argv) > 3 else {'itsfleece': 'm0', 'silentnight': 'm7', 'takemycoat': 'coat', 'sweetswans': 'sw', 'twinkle': 'n1', 'quickfox': 'n0', 'clementine': 'm3', 'coldnight': 'moon'}
for ln, k in LINES.items():
    parts = []
    for src in VER.values():
        sr, y = wavfile.read(os.path.join(HERE, '..', 'renders', 'asr', src, k + '.wav')); y = y.astype(float)
        y = y.mean(1) if y.ndim > 1 else y; parts += [y / (np.abs(y).max() + 1e-9) * 0.89, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, '%s_men_%s.wav' % (ln, SUF)); wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w); print('wrote', ln)
