"""d42: what our fricatives and h sound like next to the singers'. Per s / sh / z / zh / f / th / h token (its middle 60 %,
>= 40 ms): Welch spectrum (1024 points); levels in bands 1-2 / 2-4 / 4-6 / 6-8 / 8-11 / 11-16 kHz re the neighbouring
vowel's broadband level (the vowel's middle 40 %; the following vowel, else the preceding), the spectral peak (1-16 kHz)
and the centroid (1-16 kHz).
    python3 d42_fric.py nus [M|F]        NUS-48E sung
    python3 d42_fric.py ours TAG         renders/asr/TAG/*.wav (events from today's plan)"""
import os, sys, glob, json, numpy as np
from scipy.signal import welch
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
FR = {'s': 's', 'sh': 'sh', 'z': 'z', 'zh': 'zh', 'f': 'f', 'th': 'th', 'hh': 'h', 'h': 'h', 'ch': 'sh'}
BANDS = [(1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 11000), (11000, 16000)]


def db(p): return 10 * np.log10(p + 1e-20)


def one(x, sr, a, b, va, vb):
    d = b - a
    if d < 0.04 or vb - va < 0.06: return None
    s = x[int((a + 0.2 * d) * sr):int((b - 0.2 * d) * sr)]
    v = x[int((va + 0.3 * (vb - va)) * sr):int((va + 0.7 * (vb - va)) * sr)]
    if len(s) < 256 or len(v) < 256: return None
    f, P = welch(s, sr, nperseg=min(1024, len(s))); ref = db(np.mean(v ** 2))
    df = f[1] - f[0]; out = {}
    for lo, hi in BANDS:
        m = (f >= lo) & (f < hi); out['%d-%d' % (lo // 1000, hi // 1000)] = db(P[m].sum() * df) - ref
    m = (f >= 1000) & (f <= 16000)
    out['peak'] = float(f[m][np.argmax(P[m])]); out['centroid'] = float((f[m] * P[m]).sum() / P[m].sum())
    out['level'] = db(np.mean(s ** 2)) - ref
    return out


def nus(sex='M'):
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_%s_*.txt' % os.environ.get('NUS_MODE', 'sing'))):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (sex == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        for i in range(1, len(P) - 1):
            a, b, p = P[i]
            if p not in FR: continue
            vv = P[i + 1] if P[i + 1][2] in V else (P[i - 1] if P[i - 1][2] in V else None)
            if vv is None: continue
            r = one(x, sr, a, b, vv[0], vv[1])
            if r: R.setdefault(FR[p], []).append(r)
    return R


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import cfg, lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    R = {}
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(fn); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        T_, N_ = S.SUITE[k]; sh = float(os.environ.get('SUITE_SHIFT', '0'))
        notes, vt, ev, Tend = SC.timeline(LY.parse(T_, [(m + sh, d) for m, d in N_])); ev = sorted(ev, key=lambda e: e[2])
        spans = []
        for tv, v in vt:
            if spans and tv < spans[-1][1]: continue
            spans.append((tv, min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend])))
        for e in ev:
            p = e[1].lower()
            if p not in FR: continue
            nx = [s for s in spans if abs(s[0] - e[3]) < 0.06]; pv = [s for s in spans if abs(s[1] - e[2]) < 0.06]
            vv = nx[0] if nx else (pv[-1] if pv else None)
            if vv is None: continue
            r = one(x, sr, e[2], e[3], vv[0], vv[1])
            if r: R.setdefault(FR[p], []).append(r)
    return R


def summary(R):
    out = {}
    for c, rs in R.items():
        out[c] = {'n': len(rs)}
        for k in rs[0]:
            out[c][k] = float(np.median([r[k] for r in rs]))
    return out


if __name__ == '__main__':
    R = nus(sys.argv[2] if len(sys.argv) > 2 else 'M') if sys.argv[1] == 'nus' else ours(sys.argv[2])
    name = ('nus_' + (sys.argv[2] if len(sys.argv) > 2 else 'M')) if sys.argv[1] == 'nus' else sys.argv[2] + os.environ.get('FRIC_SUFFIX', '')
    S_ = summary(R); os.makedirs('../research/runs/d42', exist_ok=True)
    json.dump(S_, open('../research/runs/d42/fric_%s.json' % name, 'w'), indent=1)
    keys = ['n', 'level'] + ['%d-%d' % (lo // 1000, hi // 1000) for lo, hi in BANDS] + ['peak', 'centroid']
    print('%-4s ' % name[:4] + ' '.join('%7s' % k for k in keys))
    for c in ['s', 'sh', 'z', 'f', 'th', 'h']:
        if c in S_: print('%-4s ' % c + ' '.join('%7.0f' % S_[c][k] for k in keys))
