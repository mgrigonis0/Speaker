"""d43: the nasal murmur — what makes m / n sound like ng? Per m / n / ng token (middle 60 %, >= 40 ms): Welch spectrum
(2048 points); band levels 0-0.5 / 0.5-1 / 1-1.5 / 1.5-2 / 2-3 / 3-4 / 4-5 kHz re the murmur's 0-5 kHz level, and the
level re the neighbouring vowel. The oral side branch behind the closure (whole mouth for m, front for n, none for ng)
puts an anti-resonance in the murmur (Fujimura 1962; Stevens 1998 ch. 9): m ~0.75-1.25 kHz, n ~1.5-2.5, ng > 3.
    python3 d43_murmur.py nus [M|F]
    python3 d43_murmur.py ours TAG [SHIFT]     renders/asr/TAG/*.wav (or listen npy's via LISTEN=dir:voice)"""
import os, sys, glob, json, numpy as np
from scipy.signal import welch
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
NAS = {'m': 'm', 'n': 'n', 'ng': 'ng'}
BANDS = [(0, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 3000), (3000, 4000), (4000, 5000)]


def db(p): return 10 * np.log10(p + 1e-20)


def one(x, sr, a, b, va=None, vb=None):
    d = b - a
    if d < 0.04: return None
    s = x[int((a + 0.2 * d) * sr):int((b - 0.2 * d) * sr)]
    if len(s) < 512: return None
    f, P = welch(s, sr, nperseg=min(2048, len(s))); df = f[1] - f[0]
    tot = P[(f < 5000)].sum() * df
    out = {'%.1f-%.1f' % (lo / 1000, hi / 1000): db(P[(f >= lo) & (f < hi)].sum() * df) - db(tot) for lo, hi in BANDS}
    m = (f >= 400) & (f <= 4000); out['dip_hz'] = float(f[m][np.argmin(P[m])])
    if va is not None and vb - va > 0.06:
        v = x[int((va + 0.3 * (vb - va)) * sr):int((va + 0.7 * (vb - va)) * sr)]
        out['level'] = db(np.mean(s ** 2)) - db(np.mean(v ** 2))
    return out


def nus(sex='M'):
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (sex == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        for i in range(1, len(P) - 1):
            a, b, p = P[i]
            if p not in NAS: continue
            vv = P[i - 1] if P[i - 1][2] in V else (P[i + 1] if P[i + 1][2] in V else None)
            r = one(x, sr, a, b, *(vv[:2] if vv else (None, None)))
            if r: R.setdefault(NAS[p], []).append(r)
    return R


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    R = {}
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(fn); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_)); ev = sorted(ev, key=lambda e: e[2])
        spans = []
        for tv, v in vt:
            if spans and tv < spans[-1][1]: continue
            spans.append((tv, min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend])))
        for e in ev:
            p = e[1].lower()
            if p not in NAS: continue
            pv = [s for s in spans if abs(s[1] - e[2]) < 0.06]; nx = [s for s in spans if abs(s[0] - e[3]) < 0.06]
            vv = pv[-1] if pv else (nx[0] if nx else None)
            r = one(x, sr, e[2], e[3], *(vv if vv else (None, None)))
            if r: r['where'] = '%s %.2f' % (k, e[2]); R.setdefault(NAS[p], []).append(r)
    return R


if __name__ == '__main__':
    R = nus(sys.argv[2] if len(sys.argv) > 2 else 'M') if sys.argv[1] == 'nus' else ours(sys.argv[2])
    name = ('nus_' + (sys.argv[2] if len(sys.argv) > 2 else 'M')) if sys.argv[1] == 'nus' else sys.argv[2]
    out = {}
    keys = ['%.1f-%.1f' % (lo / 1000, hi / 1000) for lo, hi in BANDS] + ['dip_hz', 'level']
    print('%-8s %-3s %4s ' % (name[:8], '', 'n') + ' '.join('%8s' % k for k in keys))
    for c in ['m', 'n', 'ng']:
        if c not in R: continue
        rs = R[c]; out[c] = {'n': len(rs)}
        for k in keys:
            v = [r[k] for r in rs if k in r]
            if v: out[c][k] = float(np.median(v))
        print('%-8s %-3s %4d ' % (name[:8], c, len(rs)) + ' '.join('%8.0f' % out[c].get(k, np.nan) for k in keys))
    os.makedirs('../research/runs/d43', exist_ok=True)
    json.dump(out, open('../research/runs/d43/murmur_%s.json' % name, 'w'), indent=1)
