"""d34: the w's "kw" — is it a velar pinch (F2 meeting F3 in the w -> front vowel transition)? F2 / F3 every 10 ms from
the w's start through 120 ms (Burg), min F3 - F2 in that span. Men: sung tokens of w + front vowel (refs). Ours: words.
python3 d34_wpinch.py men | ours"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def track(x, sr, a):
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ts = np.arange(a, a + 0.12, 0.01)
    f2 = np.array([F.get_value_at_time(2, t) for t in ts]); f3 = np.array([F.get_value_at_time(3, t) for t in ts])
    return f2, f3
FRONT = ('iy', 'ih', 'ey', 'eh', 'ay', 'ae')
if sys.argv[1] == 'men':
    import refs
    R = []
    for tok, k in refs.find_phones(['w'], mode='sung'):
        ph = tok['phones']
        if k + 1 >= len(ph) or ph[k + 1][2] not in FRONT: continue
        try:
            x, sr, t0 = refs.load(tok, pad=0.1); f2, f3 = track(x, sr, ph[k][0] - t0); R.append((f2, f3))
        except Exception: pass
        if len(R) >= 120: break
    F2 = np.nanmedian([r[0] for r in R], 0); F3 = np.nanmedian([r[1] for r in R], 0); gap = [np.nanmin(r[1] - r[0]) for r in R]
    print('men w+front n %d  F2 %s\n  F3 %s\n  min F3-F2 median %.0f' % (len(R), np.round(F2).astype(int), np.round(F3).astype(int), np.nanmedian(gap)))
else:
    import line_probe as LP
    for w in ('sweet', 'twin', 'wine', 'we', 'wait', 'swim'):
        y, fs, art = LP.render_ours(w, [(50, 0.8)]); x = np.nan_to_num(np.asarray(y, float))
        e = [e for e in art['events'] if e[1].lower() == 'w'][0]
        f2, f3 = track(x, int(fs), e[2])
        print('%-6s F2 %s\n       F3 %s  min F3-F2 %.0f' % (w, np.round(f2).astype(int), np.round(f3).astype(int), np.nanmin(f3 - f2)))
