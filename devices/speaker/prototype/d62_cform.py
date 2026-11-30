import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
import d60_rf3 as RF, d44_corpus as C
from scipy.signal import resample_poly
VOW = RF.VOW
for src, mode in (('gt', 'speech'), ('gt', 'sung'), ('ours:D59C', 'sung'), ('lines:L62', 'sung')):
    R = {}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']
        hits = [i for i in range(1, len(ph) - 1) if ph[i][2] in ('l', 'n', 'd', 't') and (ph[i + 1][2] in VOW)]
        if not hits: continue
        try: x, sr = u['load'](); x = resample_poly(np.asarray(x, float), RF.FS, int(sr))
        except Exception: continue
        for i in hits:
            a0, b0, c = ph[i]
            if b0 - a0 < 0.04: continue
            pos = 'onset' if ph[i - 1][2] not in VOW else 'VCV'
            t = 0.5 * (a0 + b0) if c in ('l', 'n') else b0 + 0.008
            f = RF.formants(x, t)
            if f is None or len(f) < 3: continue
            R.setdefault(c, []).append(f[:3])
    print(src, mode, '  '.join('%s n %d F1 %.0f F2 %.0f F3 %.0f' % (c, len(v), *np.median(np.array(v), 0)) for c, v in sorted(R.items())))
