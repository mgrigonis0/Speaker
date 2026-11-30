"""d60: the h after a nasal (m / n -> h) vs after a vowel or silence, men sung, singers vs ours: the h's middle third,
2-8 kHz re the next vowel (dB) and its spectral centroid 1-10 kHz (a lip slit's jet: louder, flatter, higher).
    python3 d60_hh.py [ours:TAG ...]"""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import welch
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}


def measure(src):
    import d44_corpus as C
    R = {'nasal': [], 'other': []}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']; hits = [i for i in range(1, len(ph) - 1) if ph[i][2] == 'hh' and ph[i + 1][2] in VOW]
        if not hits: continue
        try: x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        for i in hits:
            a0, b0, _ = ph[i]; v0, v1, _ = ph[i + 1]
            if b0 - a0 < 0.03: continue
            s = x[int((a0 + (b0 - a0) / 3) * sr):int((b0 - (b0 - a0) / 3) * sr)]
            vm = 0.5 * (v0 + v1); v = x[int((vm - 0.03) * sr):int((vm + 0.03) * sr)]
            if len(s) < 256 or len(v) < 1024: continue
            f, P = welch(s, sr, nperseg=256); fv, Pv = welch(v, sr, nperseg=1024)
            hb = 10 * np.log10(P[(f >= 2000) & (f < 8000)].mean() * 6000 + 1e-20); vb = 10 * np.log10(Pv[(fv >= 2000) & (fv < 8000)].mean() * 6000 + 1e-20)
            m = (f >= 1000) & (f < 10000); cen = float(np.sum(f[m] * P[m]) / np.sum(P[m]))
            R['nasal' if ph[i - 1][2] in ('m', 'n', 'ng') else 'other'].append([hb - vb, cen, u['id']])
    return R


if __name__ == '__main__':
    for s in ['gt', 'nus'] + sys.argv[1:]:
        R = measure(s)
        for k, v in R.items():
            if not v: print('%-10s %-6s n 0' % (s, k)); continue
            a = np.array([r[:2] for r in v], float)
            print('%-10s %-6s n %3d  2-8k re vowel %+5.1f dB  centroid %4.0f Hz' % (s, k, len(a), np.median(a[:, 0]), np.median(a[:, 1])))
            if s.startswith('ours'): print('     ', [(r[2].split('/')[-1], round(r[0], 1), round(r[1])) for r in v])
