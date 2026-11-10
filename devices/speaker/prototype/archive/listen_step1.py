"""Listening file for step 1: same phrase, v2 vs gentle / medium / strong 1/f micro-fluctuation.
Dry (no reverb: reverb hides the effect), loudness-matched per segment.
Order: baritone v2, wf1, wf2, wf3, then woman v2, wf1, wf2, wf3, 0.8 s gaps, a short beep before each voice.
Writes ../renders/step1_shimmer_listen.mp3"""
import os, subprocess, numpy as np
from scipy.io import wavfile
from tube_ab import b2t, SR, OUT
st, en = int(b2t(-1.0) * SR), int((b2t(6.0) + 1.2) * SR)
gap = np.zeros(int(0.8 * SR))
beep = 0.15 * np.sin(2 * np.pi * 880 * np.arange(int(0.12 * SR)) / SR) * np.hanning(int(0.12 * SR))
parts = []
for v in ('baritone', 'woman'):
    parts += [beep, gap]
    for n in ('v2', 'wf1', 'wf2', 'wf3'):
        x = np.load(os.path.join(OUT, f'tube3_{v}_{n}.npy')).astype(float)[st:en]
        x = x / np.sqrt(np.mean(x ** 2)) * 0.08
        parts += [x, gap]
y = np.concatenate(parts); y = y / np.max(np.abs(y)) * 0.89
w = os.path.join(OUT, 'step1_shimmer_listen.wav')
wavfile.write(w, SR, (y * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k',
                os.path.join(OUT, '..', '..', 'renders', 'step1_shimmer_listen.mp3')], check=True)
print('segment length', round((en - st) / SR, 2), 's; total', round(len(y) / SR, 1), 's')
