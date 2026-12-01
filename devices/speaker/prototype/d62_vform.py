"""d62: vowel formants at the vowel's middle, men: GT speech, GT sung, ours (lines:TAG) - is a low F3 the consonants'
or the whole tract's?   python3 d62_vform.py [lines:TAG]"""
import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
import d60_rf3 as RF, d44_corpus as C
from scipy.signal import resample_poly
V = ('iy', 'ih', 'eh', 'ae', 'aa', 'ah', 'ao', 'ow', 'uw', 'ay', 'er')
for src, mode in [('gt', 'speech'), ('gt', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]:
    R = {}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = [p for p in u['phones'] if p[2] in V and p[1] - p[0] >= 0.08]
        if not ph: continue
        try: x, sr = u['load'](); x = resample_poly(np.asarray(x, float), RF.FS, int(sr))
        except Exception: continue
        for a, b, v in ph:
            f = RF.formants(x, 0.5 * (a + b))
            if f is not None and len(f) >= 3: R.setdefault(v, []).append(f[:3])
    print('%-10s %-6s' % (src, mode) + ' '.join('%s %4.0f/%4.0f/%4.0f(%d)' % (v, *np.median(np.array(R[v]), 0), len(R[v])) for v in V if v in R and len(R[v]) >= 5))
