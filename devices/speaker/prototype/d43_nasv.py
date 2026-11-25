"""d43: how early does a vowel before a nasal coda give way to the nasal, singers vs ours? Burg F2 (5 ms, 5 formants to
5 kHz) of every vowel >= 0.15 s followed by m / n (and, for reference, by an oral consonant), at 50 / 70 / 85 / 95 % of
the vowel, as F2(q) - F2(50 %) in Hz; front vowels (F2 at 50 % > 1500 Hz) and back ones apart. The velum's opening
couples the nose and pulls the measured F2 of a front vowel down (ours "range": 1703 -> 1046 Hz by 90 %).
    python3 d43_nasv.py nus | ours TAG"""
import os, sys, glob, json, numpy as np, parselmouth
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
Q = (0.5, 0.7, 0.85, 0.95)


def track(x, sr):
    fm = parselmouth.Sound(x / (np.abs(x).max() + 1e-9), sr).to_formant_burg(0.005, 5, 5000)
    return lambda t: fm.get_value_at_time(2, t)


def add(R, f2, a, b, nxt):
    v = [f2(a + q * (b - a)) for q in Q]
    if not np.all(np.isfinite(v)): return
    key = ('nasal' if nxt in ('m', 'n') else 'oral') + ('/front' if v[0] > 1500 else '/back')
    R.setdefault(key, []).append([x - v[0] for x in v[1:]])


def nus():
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        idx = [i for i in range(len(P) - 1) if P[i][2] in V and P[i][1] - P[i][0] >= 0.15 and P[i + 1][2] not in V | {'sil', 'sp'}]
        if not idx: continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x; f2 = track(x, sr)
        for i in idx: add(R, f2, P[i][0], P[i][1], P[i + 1][2])
    return R


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    R = {}
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(fn); x = x.astype(float); f2 = track(x, sr)
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_)); ev = sorted(ev, key=lambda e: e[2]); last = -1
        for tv, v in vt:
            if tv < last: continue
            nx = [e for e in ev if e[2] > tv + 0.02]
            if not nx: continue
            b = nx[0][2]; last = b
            if b - tv >= 0.15: add(R, f2, tv, b, nx[0][1].lower())
    return R


if __name__ == '__main__':
    R = nus() if sys.argv[1] == 'nus' else ours(sys.argv[2]); name = 'nus' if sys.argv[1] == 'nus' else sys.argv[2]
    out = {}
    for k in sorted(R):
        a = np.array(R[k]); out[k] = [len(a)] + np.median(a, 0).tolist()
        print('%-5s %-12s n %4d  F2 - F2(50%%) at 70 / 85 / 95 %%: %s' % (name[:5], k, len(a), ' '.join('%+5.0f' % v for v in np.median(a, 0))))
    os.makedirs('../research/runs/d43', exist_ok=True)
    json.dump(out, open('../research/runs/d43/nasv_%s.json' % name, 'w'), indent=1)
