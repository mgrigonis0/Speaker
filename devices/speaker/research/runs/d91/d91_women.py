"""d91: do VocalSet's women keep voicing through b / d in Row Row? The longest unvoiced gap (ms, Praat pitch) around
each boundary into boat / down / but / dream (from 0.12 s before the syllable's note to 0.08 s after), straight, women 1-9."""
import os, sys, glob, json
import numpy as np, parselmouth
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'd89')); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'd90'))
import d90_words as W
from scipy.io import wavfile
def gap(f0, tp, a, b):
    m = (tp >= a) & (tp <= b); v = f0[m] > 0; best = cur = 0
    for x in v:
        cur = 0 if x else cur + 1; best = max(best, cur)
    return best * (tp[1] - tp[0]) * 1000
res = {}
for k in range(1, 10):
    f = glob.glob(os.path.join(W.VS, 'female%d' % k, 'excerpts', 'straight', '*row*'))[0]
    sr, x = wavfile.read(f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    p = parselmouth.Sound(x / np.abs(x).max(), float(sr)).to_pitch_ac(time_step=0.005, pitch_floor=100, pitch_ceiling=1000)
    f0 = p.selected_array['frequency']; tp = p.xs()
    for a, b, w in W.spans_of(k):
        if w in ('boat', 'down', 'but', 'dream'): res.setdefault(w, []).append(gap(f0, tp, a - 0.12, a + 0.08))
for w, v in res.items(): print(w, 'median gap %.0f ms' % np.median(v), np.round(v).astype(int).tolist())
