"""d66: the real l's spectrum, the test for the lateral: band levels (1/3 octave 1-6.3 kHz re 0.1-1 kHz) in the middle
third of l's >= 60 ms between vowels or after one, and LPC F1-F3; men: GT speech / sung, NUS sung.
    python3 d66_lref.py [lines:TAG]   -> research/runs/d66/lref.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, d60_rf3 as RF
from scipy.signal import welch, resample_poly
BANDS = [(1000, 1260), (1260, 1590), (1590, 2000), (2000, 2520), (2520, 3170), (3170, 4000), (4000, 5040), (5040, 6350)]
VOW = RF.VOW


def prof(s, sr):
    f, P = welch(s, sr, nperseg=min(1024, len(s))); ref = 10 * np.log10(P[(f >= 100) & (f < 1000)].sum() + 1e-20)
    return [10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-20) - ref for lo, hi in BANDS]


out = {}
for src, mode in [('gt', 'speech'), ('gt', 'sung'), ('nus', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]:
    R = {'on': [], 'coda': []}; Fm = {'on': [], 'coda': []}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']
        hits = [i for i in range(1, len(ph)) if ph[i][2] == 'l' and ph[i][1] - ph[i][0] >= 0.06 and ph[i - 1][2] in VOW]
        if not hits: continue
        try: x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        if sr < 32000: continue
        x11 = resample_poly(x, RF.FS, int(sr))
        for i in hits:
            a, b, _ = ph[i]; pos = 'on' if i + 1 < len(ph) and ph[i + 1][2] in VOW else 'coda'
            s = x[int((a + (b - a) / 3) * sr):int((b - (b - a) / 3) * sr)]
            if len(s) < 512: continue
            R[pos].append(prof(s, sr)); F = RF.formants(x11, 0.5 * (a + b))
            if F is not None and len(F) >= 3: Fm[pos].append(F[:3])
    for pos in R:
        if len(R[pos]) < 5: continue
        p = np.median(np.array(R[pos]), 0); F = np.median(np.array(Fm[pos]), 0)
        out['%s %s %s' % (src, mode, pos)] = dict(n=len(R[pos]), bands=p.round(1).tolist(), F=F.round().tolist())
        print('%-10s %-6s %-4s n %3d  F %4.0f/%4.0f/%4.0f  bands %s' % (src, mode, pos, len(R[pos]), *F, ' '.join('%d:%+.0f' % (lo // 100, v) for (lo, hi), v in zip(BANDS, p))), flush=True)
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd66'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd66', 'lref.json'), 'w'), indent=1)
