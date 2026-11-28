"""d52: listening files, men: A today (D51G) | B + the velum by the closure, the coda l at its label, the affricate at one place (D52A).
    python3 d52_listen.py  -> renders/listen_d52/<line>_men_A_B.mp3"""
import os, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d52'); os.makedirs(OUT, exist_ok=True)
VER = {'A': 'D51G', 'B': 'D52A'}
LINES = {'moon': 'moon', 'home': 'm5', 'oldmacdonald': 'm2', 'hold': 'n3', 'jingle': 'm6', 'mary': 'm0'}
for ln, k in LINES.items():
    parts = []
    for tag, src in VER.items():
        sr, y = wavfile.read(os.path.join(HERE, '..', 'renders', 'asr', src, k + '.wav')); y = y.astype(float)
        y = y.mean(1) if y.ndim > 1 else y; y = y / (np.abs(y).max() + 1e-9) * 0.89
        parts += [y, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, '%s_men_A_B.wav' % ln)
    wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w)
    print('wrote', os.path.basename(w[:-4] + '.mp3'))
