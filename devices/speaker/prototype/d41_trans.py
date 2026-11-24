"""d41: how consonants and vowels overlap, singers vs ours. Burg F2 (5 ms, max 5 kHz). For a vowel >= 0.15 s:
  CV (after an onset consonant of class K): F2 from the vowel's first frame to its middle (40-60 % median); the time after
  the vowel's onset at which F2 is within 20 % of that change of the middle value (t80, ms), if the change >= 150 Hz.
  VC (before a coda / next consonant of class K): the time before the consonant at which F2 has left the middle value by
  20 % of the change to the vowel's last frame (t20, ms), if that change >= 150 Hz.
Classes: stop, nasal, fric, l, r, w, y, h.
    python3 d41_trans.py nus           NUS-48E men sung
    python3 d41_trans.py ours TAG      renders/asr/TAG/*.wav, spans and classes from today's plan"""
import os, sys, glob, json, numpy as np, parselmouth
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
CL = {**{p: 'stop' for p in 'p b t d k g'.split()}, **{p: 'nasal' for p in 'm n ng'.split()},
      **{p: 'fric' for p in 'f v th dh s z sh zh'.split()}, 'l': 'l', 'r': 'r', 'w': 'w', 'y': 'y', 'hh': 'h', 'h': 'h'}


def f2track(x, sr):
    fm = parselmouth.Sound(x / (np.abs(x).max() + 1e-9), sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ts = np.array(fm.ts()); f = np.array([fm.get_value_at_time(2, t) for t in ts]); return ts, f


def measure(ts, f, a, b, kin, kout):
    out = {}
    m = (ts >= a) & (ts <= b); t = ts[m]; g = f[m]
    if len(t) < 20 or np.mean(np.isfinite(g)) < 0.9: return out
    ok = np.isfinite(g); g = np.interp(t, t[ok], g[ok]); d = b - a
    mid = np.median(g[(t >= a + 0.4 * d) & (t <= a + 0.6 * d)])
    if kin and abs(g[0] - mid) >= 150:
        near = np.abs(g - mid) <= 0.2 * abs(g[0] - mid); k = np.argmax(near & (t <= a + 0.6 * d))
        out['cv'] = (kin, 1000 * (t[k] - a))
    if kout and abs(g[-1] - mid) >= 150:
        lv = np.abs(g - mid) >= 0.2 * abs(g[-1] - mid); idx = np.where(lv & (t >= a + 0.4 * d))[0]
        if len(idx): out['vc'] = (kout, 1000 * (b - t[idx[0]]))
    return out


def nus():
    import atlas as AT
    from scipy.io import wavfile
    R = []
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        ts, f = f2track(x, sr)
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        for i in range(1, len(P) - 1):
            a, b, p = P[i]
            if p not in V or b - a < 0.15: continue
            R.append(measure(ts, f, a, b, CL.get(P[i - 1][2]), CL.get(P[i + 1][2])))
    return R


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import cfg, lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    R = []
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(fn); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        ts, f = f2track(x, sr)
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_)); ev = sorted(ev, key=lambda e: e[2]); last = -1
        for tv, v in vt:
            if tv < last: continue
            b = min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend]); last = b
            if b - tv < 0.15: continue
            pre = [e for e in ev if abs(e[3] - tv) < 0.03]; nxt = [e for e in ev if abs(e[2] - b) < 0.005]
            kin = CL.get(pre[-1][1].lower()) if pre else None; kout = CL.get(nxt[0][1].lower()) if nxt else None
            R.append(measure(ts, f, tv, b, kin, kout))
    return R


if __name__ == '__main__':
    R = nus() if sys.argv[1] == 'nus' else ours(sys.argv[2])
    name = 'nus' if sys.argv[1] == 'nus' else sys.argv[2]
    out = {}
    for key, lab in (('cv', 'CV: F2 within 20 % of the vowel middle, ms after the vowel onset'), ('vc', 'VC: F2 leaves the middle by 20 %, ms before the consonant')):
        print(name, lab)
        for k in ['stop', 'nasal', 'fric', 'l', 'r', 'w', 'y', 'h']:
            v = np.array([r[key][1] for r in R if key in r and r[key][0] == k])
            if len(v) >= 3:
                out['%s_%s' % (key, k)] = [len(v)] + np.percentile(v, [25, 50, 75]).tolist()
                print('   %-6s n %4d  median %4.0f  IQR %4.0f-%4.0f' % (k, len(v), *np.percentile(v, [50, 25, 75])))
    os.makedirs('../research/runs/d41', exist_ok=True)
    json.dump(out, open('../research/runs/d41/trans_%s.json' % name, 'w'), indent=1)
