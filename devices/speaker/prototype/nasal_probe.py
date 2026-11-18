"""D7b (2026-11-18): the nasal murmur's spectrum. Measurement only. For m n ng tokens before a vowel: band levels of the
murmur's middle 60 % re the next vowel's middle (dB): 0-0.5 / 0.5-1 / 1-2 / 2-3 / 3-5 kHz. Men (six atlas men, NUS), ours
and CHIMERA on the fast bench.
    python3 nasal_probe.py TAG"""
import os, sys, glob, json
import numpy as np
from scipy.signal import welch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
B = ((60, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 5000))
def toks(path, seg):
    sr, x = HB.read_wav(path); out = []
    def bl(a, b):
        y = x[int(a * sr):int(b * sr)]
        if len(y) < 512: y = np.concatenate([y, np.zeros(512 - len(y))])
        f, P = welch(y, sr, nperseg=512); return np.array([10 * np.log10(P[(f >= lo) & (f < hi)].mean() + 1e-20) for lo, hi in B])
    for i in range(len(seg) - 1):
        a, b, p = seg[i]; nx = seg[i + 1]
        if p in ('m', 'n', 'ng') and nx[2] in HB.VOWELS and b - a > 0.04:
            out.append((p, bl(a + 0.2 * (b - a), b - 0.2 * (b - a)) - bl(nx[0] + 0.3 * (nx[1] - nx[0]), nx[1] - 0.3 * (nx[1] - nx[0]))))
    return out
def men():
    import atlas as AT
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] in AT.MEN and os.path.exists(os.path.join(HB.NUS_WAV, name + '.wav')):
            R += toks(os.path.join(HB.NUS_WAV, name + '.wav'), [s for s in HB.labels(name) if s[2] not in ('sil', 'sp')])
    return R
def bench(kind, tag):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            import cx_probe as CX
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx)); S = json.load(open(fn + '.seg.json'))['segments']
            R += toks(fn + '.wav', [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
        R += toks(fn + '.wav', [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']])
    return R
if __name__ == '__main__':
    tag = sys.argv[1]; res = {}
    for name, R in (('men', men()), ('ours', bench('ours', tag)), ('chimera', bench('chimera', tag))):
        M = np.median([r for p, r in R], 0); res[name] = dict(n=len(R), bands=np.round(M, 1).tolist())
        print('%-8s n %3d  murmur re vowel (60-500 / 0.5-1 / 1-2 / 2-3 / 3-5 kHz): %s' % (name, len(R), np.round(M, 1)))
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd7'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd7', 'nasal_%s.json' % tag), 'w'), indent=1)
