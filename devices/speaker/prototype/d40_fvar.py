"""d40: do a held vowel's formants move? Per sung vowel >= 0.40 s (its middle 70 %), Burg F1 / F2 every 5 ms (max 5 kHz),
in cents re the vowel's median: the straight-line trend over the vowel (cents / s), the slow wander after the trend
(< 3 Hz, sd cents) and the fast part (3-15 Hz, sd cents, includes tracker noise: compare like with like). Ours and the
NUS men measured the same way.
    python3 d40_fvar.py nus | ours TAG"""
import os, sys, glob, json, numpy as np, parselmouth
from scipy.signal import butter, sosfiltfilt
FR = 200.0
V = set('aa ae ah ao eh er ih iy uh uw ow ey ay aw oy'.split())


def bp(x, lo, hi):
    ny = FR / 2
    s = butter(2, hi / ny, 'lp', output='sos') if lo is None else butter(2, [lo / ny, hi / ny], 'bp', output='sos')
    return sosfiltfilt(s, x) if len(x) > 30 else np.zeros_like(x)


def vowel(fm, a, b):
    d = b - a; t = np.arange(a + 0.15 * d, b - 0.15 * d, 1 / FR)
    if len(t) < 50: return None
    out = {}
    for i, nm in ((1, 'F1'), (2, 'F2')):
        f = np.array([fm.get_value_at_time(i, q) for q in t], float)
        ok = np.isfinite(f) & (f > 0)
        if ok.mean() < 0.9: return None
        f = np.interp(t, t[ok], f[ok]); c = 1200 * np.log2(f / np.median(f))
        fit = np.polyfit(t - t[0], c, 1); r = c - np.polyval(fit, t - t[0])
        out[nm + '_trend'] = abs(fit[0]); out[nm + '_slow'] = np.std(bp(r, None, 3.0)); out[nm + '_fast'] = np.std(bp(r, 3.0, 15.0))
    return out


def run(files_spans):
    R = []
    for x, sr, spans in files_spans:
        fm = parselmouth.Sound(x / (np.abs(x).max() + 1e-9), sr).to_formant_burg(time_step=1 / FR, max_number_of_formants=5, maximum_formant=5000)
        R += [r for r in (vowel(fm, a, b) for a, b in spans if b - a >= 0.40) if r]
    return R


def nus():
    import atlas as AT
    from scipy.io import wavfile
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        sp = [(float(a), float(b)) for a, b, p in (l.split() for l in open(lab) if l.strip()) if p in V]
        yield x, sr, sp


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import cfg, lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    for f in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(f)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(f); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_)); sp = []
        for tv, v in vt:
            if sp and tv < sp[-1][1]: continue
            sp.append((tv, min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend])))
        yield x, sr, sp


if __name__ == '__main__':
    R = run(nus() if sys.argv[1] == 'nus' else ours(sys.argv[2]))
    print('%s n %d vowels >= 0.4 s' % (sys.argv[1], len(R)))
    for k in ['F1_trend', 'F1_slow', 'F1_fast', 'F2_trend', 'F2_slow', 'F2_fast']:
        v = np.array([r[k] for r in R]); print('  %-9s median %6.1f  IQR %6.1f-%6.1f' % (k, np.median(v), *np.percentile(v, [25, 75])))
