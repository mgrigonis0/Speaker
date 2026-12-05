"""d91c: voice onset after the release of b / d (boat, down, but, dream): ms from the release (the women's detector) to the
first voiced frame that starts >= 30 ms of voicing (Praat pitch). Women 1-9 vs ours (the same notes).
    python3 -I d91_vot.py women | ours"""
import os, sys, glob
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d91_burst as DB
from scipy.io import wavfile
W = DB.W; B = DB.B
def vot(x, sr, t):
    p = parselmouth.Sound(x / np.abs(x).max(), float(sr)).extract_part(max(0, t - 0.05), t + 0.2).to_pitch_ac(time_step=0.002, pitch_floor=100, pitch_ceiling=1000)
    f0 = p.selected_array['frequency'] > 0; tp = p.xs() + max(0, t - 0.05); run = 15
    for i in range(len(f0) - run):
        if tp[i] >= t - 0.01 and f0[i:i + run].all(): return (tp[i] - t) * 1000
    return None
res = {}
if sys.argv[1] == 'women':
    for k in range(1, 10):
        f = glob.glob(os.path.join(W.VS, 'female%d' % k, 'excerpts', 'straight', '*row*'))[0]
        sr, x = wavfile.read(f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
        for a, b, w in W.spans_of(k):
            if w in DB.SY: res.setdefault(w, []).append(vot(x, sr, DB.onset(x, sr, a - 0.12, a + 0.05)))
else:
    sys.path.insert(0, B.PROTO); os.chdir(B.PROTO)
    import line_probe as LP
    for k in range(1, 10):
        for t0, text, notes in B.phrases(k):
            y, fs, art = LP.render_ours(text, notes); y = np.nan_to_num(np.asarray(y, float))
            sp = W.vowel_spans(art, B.sylls(k, t0)); rel = [e for e in art['events'] if e[1] in ('b', 'd')]
            for a, b, w in sp:
                r = [e[3] for e in rel if abs(e[3] - a) < 0.15]
                if w in DB.SY and r: res.setdefault(w, []).append(vot(y, fs, DB.onset(y, fs, r[0] - 0.05, r[0] + 0.06)))
for w in DB.SY:
    v = [q for q in res.get(w, []) if q is not None]
    if v: print(w, 'voice onset after release: median %.0f ms' % np.median(v), np.round(v).astype(int).tolist())
