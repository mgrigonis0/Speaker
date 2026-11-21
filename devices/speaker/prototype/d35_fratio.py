"""d35: sung vowel formants, library women vs men (refs, Burg at the vowel's middle, notes below 300 Hz so F1 is
resolved): median F1 / F2 / F3 per vowel and the women / men ratios. python3 d35_fratio.py"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs
V = ('iy', 'ih', 'eh', 'ae', 'aa', 'ah', 'ao', 'uh', 'uw')
def med(sex, v):
    R = []
    for tok, k in refs.find_phones([v], mode='sung', sex=sex):
        ph = tok['phones']; a, b = ph[k][0], ph[k][1]
        if b - a < 0.12: continue
        try: x, sr, t0 = refs.load(tok, pad=0.0)
        except Exception: continue
        m = 0.5 * (a + b) - t0; S = parselmouth.Sound(x, sr)
        P = S.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=900)
        f0 = P.get_value_at_time(m)
        if not f0 or f0 != f0 or f0 > 300: continue
        F = S.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500 if sex == 'F' else 5000)
        f = [F.get_value_at_time(q, m) for q in (1, 2, 3)]
        if all(np.isfinite(f)): R.append(f)
        if len(R) >= 40: break
    return np.median(R, 0) if len(R) >= 8 else None, len(R)
rat = []
for v in V:
    m, nm = med('M', v); f, nf = med('F', v)
    if m is None or f is None: print(v, 'n', nm, nf); continue
    r = f / m; rat.append(r)
    print('%-3s men %s (n %d)  women %s (n %d)  ratio %s' % (v, np.round(m).astype(int), nm, np.round(f).astype(int), nf, np.round(r, 2)))
print('median ratio F1 F2 F3:', np.round(np.median(rat, 0), 3))
