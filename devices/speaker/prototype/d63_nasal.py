"""d63: does ours sound like a clogged nose? (user 01:17). Men: GTSinger tenor sung / speech, NUS sung, ours (lines:TAG).
1. the nasal murmur (m n ng, >= 50 ms, middle half): band levels re its 0.1-8 kHz total, and its level re the next
   vowel (a clogged nose: a weak, dull murmur, an m that turns to b)
2. vowels: the spectrum's balance in their middle, 0.1-8 kHz bands re total, for vowels next to a nasal vs not
    python3 d63_nasal.py [lines:TAG]"""
import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
import d44_corpus as C
from scipy.signal import welch
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
B = [(100, 400), (400, 800), (800, 1500), (1500, 2500), (2500, 4000), (4000, 8000)]
def bands(x, sr):
    f, P = welch(x, sr, nperseg=1024); tot = P[(f >= 100) & (f < 8000)].sum()
    return [10 * np.log10(P[(f >= a) & (f < b)].sum() / tot + 1e-20) for a, b in B], 10 * np.log10(tot + 1e-20)
for src, mode in [('gt', 'speech'), ('gt', 'sung'), ('nus', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]:
    M = []; Vn = []; Vo = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']
        try: x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        if sr < 32000: continue
        for i, (a, b, p) in enumerate(ph):
            if p in ('m', 'n', 'ng') and b - a >= 0.05 and i + 1 < len(ph) and ph[i + 1][2] in VOW and ph[i + 1][1] - ph[i + 1][0] >= 0.08:
                s = x[int((a + .25 * (b - a)) * sr):int((b - .25 * (b - a)) * sr)]; va, vb = ph[i + 1][0], ph[i + 1][1]
                v = x[int((0.5 * (va + vb) - .03) * sr):int((0.5 * (va + vb) + .03) * sr)]
                if len(s) < 1024 or len(v) < 1024: continue
                bs, ls = bands(s, sr); _, lv = bands(v, sr); M.append(bs + [ls - lv])
            if p in VOW and b - a >= 0.1:
                v = x[int((0.5 * (a + b) - .03) * sr):int((0.5 * (a + b) + .03) * sr)]
                if len(v) < 1024: continue
                nb = (i > 0 and ph[i - 1][2] in ('m', 'n', 'ng')) or (i + 1 < len(ph) and ph[i + 1][2] in ('m', 'n', 'ng'))
                (Vn if nb else Vo).append(bands(v, sr)[0])
    f = lambda a: ' '.join('%+5.1f' % v for v in np.median(np.array(a), 0)) if len(a) else '-'
    print('%-9s %-6s murmur n %3d bands %s  re vowel %s' % (src, mode, len(M), f([m[:6] for m in M]), f([m[6:] for m in M])))
    print('%-16s vowels next to nasal n %4d %s | others n %4d %s' % ('', len(Vn), f(Vn), len(Vo), f(Vo)))
print('bands: 0.1-0.4 0.4-0.8 0.8-1.5 1.5-2.5 2.5-4 4-8 kHz, dB re the 0.1-8 kHz total')
