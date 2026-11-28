"""d51 (from d48_listen): listening files, men only, from the 22-line renders: A today's defaults (D47A) | B the f's labiodental geometry
(SPEAKER_LDGEOM 0.5, V2_JLAB 1.5: D48F) | C B + the sinus cavities' mucosa walls (V2_SINWALL 1: D48S).
    python3 d48_listen.py  -> renders/listen_d51/<line>_men_A_B_C_D.mp3"""
import os, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d51'); os.makedirs(OUT, exist_ok=True)
VER = {'A': 'D50A', 'B': 'D51G', 'C': 'D51B', 'D': 'D51V'}
LINES = {'home': 'm5', 'mary': 'm0', 'oldmacdonald': 'm2', 'clementine': 'm3', 'moon': 'moon'}
for ln, k in LINES.items():
    parts = []
    for tag, src in VER.items():
        sr, y = wavfile.read(os.path.join(HERE, '..', 'renders', 'asr', src, k + '.wav')); y = y.astype(float)
        y = y.mean(1) if y.ndim > 1 else y; y = y / (np.abs(y).max() + 1e-9) * 0.89
        parts += [y, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, '%s_men_A_B_C_D.wav' % ln)
    wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w)
    print('wrote', os.path.basename(w[:-4] + '.mp3'))
