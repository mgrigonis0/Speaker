"""D7 (2026-11-18): voicing through voiced obstruents. Measurement only.
For b d g v z dh zh jh tokens (between vowels or after a nasal / liquid): the voiced fraction (Praat, 5 ms frames) of the
consonant, and the voice-bar level (60-500 Hz, dB re the next vowel's 60-500 Hz). Men (the six atlas men's NUS sung
files), ours and CHIMERA on the fast bench (man-timed).
    python3 voicebar_probe.py TAG"""
import os, sys, glob, json
import numpy as np, parselmouth
from scipy.signal import welch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
VO = ('b', 'd', 'g', 'v', 'z', 'dh', 'zh', 'jh')


def tokens(path, seg):
    s = parselmouth.Sound(path); P = s.to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=600)
    sr, x = HB.read_wav(path); out = []
    def lv(a, b):
        y = x[int(a * sr):int(b * sr)]
        if len(y) < 256: y = np.concatenate([y, np.zeros(256 - len(y))])
        f, Pw = welch(y, sr, nperseg=256); return 10 * np.log10(Pw[(f >= 60) & (f < 500)].mean() + 1e-20)
    for i in range(1, len(seg) - 1):
        a, b, p = seg[i]
        if p not in VO or b - a < 0.03: continue
        nx = seg[i + 1]
        if nx[2] not in HB.VOWELS: continue
        ts = np.arange(a + 0.005, b - 0.005, 0.005)
        f0 = np.array([P.get_value_at_time(t) for t in ts])
        out.append(dict(ph=p, voiced=float(np.mean(np.isfinite(f0) & (f0 > 0))), bar=float(lv(a + 0.2 * (b - a), b - 0.2 * (b - a)) - lv(nx[0] + 0.25 * (nx[1] - nx[0]), nx[1] - 0.25 * (nx[1] - nx[0])))))
    return out


def men():
    import atlas as AT
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        w = os.path.join(HB.NUS_WAV, name + '.wav')
        if os.path.exists(w): R += tokens(w, [s for s in HB.labels(name) if s[2] not in ('sil', 'sp')])
    return R


def bench(kind, tag):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            import cx_probe as CX
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx)); S = json.load(open(fn + '.seg.json'))['segments']
            R += tokens(fn + '.wav', [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
        R += tokens(fn + '.wav', [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']])
    return R


def show(name, R):
    for grp, ph in (('stops b d g', ('b', 'd', 'g')), ('fricatives v z dh zh', ('v', 'z', 'dh', 'zh')), ('all', VO)):
        S = [r for r in R if r['ph'] in ph]
        if S: print('%-8s %-22s n %4d  voiced %3.0f %%  voice bar %+5.1f dB' % (name, grp, len(S), 100 * np.median([r['voiced'] for r in S]), np.median([r['bar'] for r in S])))
    return dict(voiced=float(np.median([r['voiced'] for r in R])), bar=float(np.median([r['bar'] for r in R])), n=len(R))


if __name__ == '__main__':
    tag = sys.argv[1]
    res = dict(men=show('men', men()), ours=show('ours', bench('ours', tag)), chimera=show('chimera', bench('chimera', tag)))
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd7'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd7', 'voicebar_%s.json' % tag), 'w'), indent=1)
