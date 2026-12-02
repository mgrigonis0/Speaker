#!/usr/bin/env python3
"""Compare the live preview's steady vowels (preview_cli ... steady) with the Python body's own held vowels at the same
note and defaults: pitch (median f0, Praat) and the long-term spectrum in third-octave bands (dB re each one's level).
    python3 preview_check.py PREVIEW_STEADY.wav"""
import os
import sys

import numpy as np
import parselmouth
from scipy.io import wavfile
from scipy.signal import welch

PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "prototype")
sys.path.insert(0, PROTO)
os.chdir(PROTO)
import cfg  # noqa: F401,E402
import voice  # noqa: E402

sr, x = wavfile.read(sys.argv[1]); x = x.astype(float) / 32768
VOW = [("ah", "ah[AA1]"), ("eh", "eh[EH1]"), ("ee", "ee[IY1]"), ("oo", "oo[UW1]")]
bands = [100 * 2 ** (k / 3) for k in range(0, 21)]          # 100 Hz .. 10 kHz


def f0(y, sr):
    p = parselmouth.Sound(y, sr).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    p = p[p > 0]
    return float(np.median(p)) if len(p) else 0.0


def ltas(y, sr):
    f, P = welch(y, sr, nperseg=4096)
    b = np.array([10 * np.log10(P[(f >= lo / 2 ** (1 / 6)) & (f < lo * 2 ** (1 / 6))].sum() + 1e-30) for lo in bands])
    return b - b.max()


print("vowel   f0 py / preview (cents)   spectrum: mean |diff| dB, 100 Hz-1k / 1-4k / 4-10k")
for k, (name, tok) in enumerate(VOW):
    seg = x[int((k * 3.6 + 1.0) * sr):int((k * 3.6 + 2.8) * sr)]      # the preview's steady middle
    y, ysr, _, _ = voice.sing(tok, [(50, 3.0)])
    y = np.asarray(y, float); ys = y[int(1.2 * ysr):int(3.0 * ysr)]
    fa, fb = f0(ys, ysr), f0(seg, sr)
    la, lb = ltas(ys, ysr), ltas(seg, sr)
    d = np.abs(la - lb); bb = np.array(bands)
    print("%-6s %6.1f / %6.1f (%+5.0f c)        %4.1f / %4.1f / %4.1f" % (name, fa, fb, 1200 * np.log2(fb / fa) if fa and fb else 0,
          d[bb < 1000].mean(), d[(bb >= 1000) & (bb < 4000)].mean(), d[bb >= 4000].mean()))
