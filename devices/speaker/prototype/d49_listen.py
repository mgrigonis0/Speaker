"""d49 (from d48_listen): listening files, men only, from the 22-line renders: A today (C of d48: D48S) | B d40's o postures restored (SPEAKER_VOPEN_SKIP
'ow1n oo oy0': D49O) | C B + the sung s front (SPEAKER_FRONT_K 0.65) + the s -> f hand-over (SPEAKER_FFHAND 1: D49F).
    python3 d48_listen.py  -> renders/listen_d49/<line>_men_A_B_C.mp3"""
import os, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d49'); os.makedirs(OUT, exist_ok=True)
VER = {'A': 'D48S', 'B': 'D49O', 'C': 'D49F'}
LINES = {'home': 'm5', 'mary': 'm0', 'oldmacdonald': 'm2', 'seashells': 'n4', 'coat': 'coat'}
for ln, k in LINES.items():
    parts = []
    for tag, src in VER.items():
        sr, y = wavfile.read(os.path.join(HERE, '..', 'renders', 'asr', src, k + '.wav')); y = y.astype(float)
        y = y.mean(1) if y.ndim > 1 else y; y = y / (np.abs(y).max() + 1e-9) * 0.89
        parts += [y, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, '%s_men_A_B_C.wav' % ln)
    wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w)
    print('wrote', os.path.basename(w[:-4] + '.mp3'))
