"""d51: how nasal are the vowels next to nasals? A1-P0 (Chen 1997): A1 = the harmonic nearest F1 (dB), P0 = the
strongest harmonic at 150-350 Hz (the nasal pole), from a 40 ms Hann spectrum at 20 / 50 / 80 % of each non-high vowel
(F1 > 400 Hz); lower = more nasal. Contexts: N_V (nasal before), V_N (nasal after), oral (oral consonants or pause both
sides). Singers (NUS / GTSinger men sung) vs ours; the nasal effect = context median - the same vowels' oral median.
    python3 d51_nasality.py nus gt ours:TAG ...   -> research/runs/d51/nas_<src>.parquet"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
LOWV = set('aa ae ah ao aw ay eh ey ow oy'.split()); NAS = {'m', 'n', 'ng'}; V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd51')


def a1p0(x, sr, t, f0, F1):
    n = int(0.04 * sr); s = x[int(t * sr) - n // 2:int(t * sr) + n // 2]
    if len(s) < n or not (f0 > 60) or not (F1 > 400): return np.nan
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8 * n)); f = np.fft.rfftfreq(8 * n, 1 / sr)
    amp = lambda fc: 20 * np.log10(S[(f > fc - 0.3 * f0) & (f < fc + 0.3 * f0)].max() + 1e-12)
    hs = f0 * np.arange(1, int(4000 / f0) + 1)
    h1 = hs[np.argmin(np.abs(hs - F1))]
    p0c = [h for h in hs if 150 <= h <= 350 and abs(h - h1) > 0.5 * f0]
    if not p0c: return np.nan
    return amp(h1) - max(amp(h) for h in p0c)


R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        try:
            x, sr = u['load'](); x = np.asarray(x, float); snd = parselmouth.Sound(x, sr)
            pt = snd.to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=600); fm = snd.to_formant_burg(0.005, 5, 5000)
        except Exception: continue
        for i, (a, b, p) in enumerate(ph):
            if p not in LOWV or b - a < 0.12: continue
            pv = ph[i - 1][2] if i else 'sil'; nx = ph[i + 1][2] if i + 1 < len(ph) else 'sil'
            ctx = 'N_V' if pv in NAS and nx not in NAS else 'V_N' if nx in NAS and pv not in NAS else 'N_V_N' if pv in NAS and nx in NAS else ('oral' if pv not in V and nx not in V else None)
            if ctx is None: continue
            r = dict(src=src, v=p, ctx=ctx, where='%s %.2f' % (u['id'], a))
            for q in (0.2, 0.5, 0.8):
                t = a + q * (b - a); r['a%d' % int(q * 100)] = a1p0(x, sr, t, pt.get_value_at_time(t), fm.get_value_at_time(1, t))
            R.append(r)
    d = pd.DataFrame(R[-100000:]); 
d = pd.DataFrame(R); d.to_parquet(os.path.join(OUT, 'nas_%s.parquet' % '_'.join(s.replace(':', '-') for s in sys.argv[1:])[:60]))
cols = ['a20', 'a50', 'a80']
for src in d.src.unique():
    s = d[d.src == src]; oral = s[s.ctx == 'oral'].groupby('v')[cols].median()
    print('== %s  (A1-P0 dB, median; and the nasal context minus the same vowels oral)' % src)
    for ctx in ('oral', 'N_V', 'V_N', 'N_V_N'):
        c = s[s.ctx == ctx]
        if not len(c): continue
        diff = (c.set_index('v')[cols] - oral.reindex(c.v).values).median()
        print('  %-6s n %4d  A1-P0 %s   re oral %s' % (ctx, len(c), np.round(c[cols].median().values, 1), np.round(diff.values, 1)))
