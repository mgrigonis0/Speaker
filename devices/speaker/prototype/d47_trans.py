"""d47: how singers move between notes. For each pair of consecutive sung vowels in a phrase (both >= 0.15 s, gap <= 0.4 s,
pitches P0 / P1 = medians of their middle 50 %, interval I = P1 - P0 >= 50 c in size), the pitch track (Praat cc, 5 ms)
from the first vowel's middle to the second's, as progress p(t) = (c(t) - P0) / I:
  r_on    1 - p at the second vowel's first voiced frame (1 = still on the old note, 0 = already on the new)
  t10 / t50 / t90   first time p >= 0.1 / 0.5 / 0.9, re the second vowel's label onset (s; negative = before)
  dur     t90 - t10 (s), only where the track is voiced through it
  over    max(p) - 1 over the second vowel's first 150 ms (overshoot, share of I)
  bridge  voiced all the way between the two middles (legato through the consonant)
Fresh starts (vowel after silence / a pause > 0.4 s) give a separate row: the onset offset re P1 (cents, first 30 ms)
and the time to within +-30 c.
    python3 d47_trans.py nus gt ours:TAG ...   -> research/runs/d47/trans_<src>.parquet + a summary"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parselmouth, d44_corpus as C
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd47')


def track(u):
    x, sr = u['load'](); x = np.asarray(x, float); x /= np.abs(x).max() + 1e-9
    pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    ts = np.array(pt.xs()); f = pt.selected_array['frequency']
    c = np.where(f > 0, 1200 * np.log2(np.maximum(f, 1e-9) / 55.0), np.nan)
    return ts, c


def one(u):
    ts, c = track(u)
    vs = [(a, b, p) for a, b, p in u['phones'] if p in V and b - a >= 0.15]
    rows = []
    def med(a, b):
        d = b - a; m = (ts >= a + 0.25 * d) & (ts <= b - 0.25 * d) & np.isfinite(c)
        return np.median(c[m]) if m.sum() >= 5 else np.nan
    prev_end = -1.0; prev = None
    for a, b, p in vs:
        P1 = med(a, b)
        gap = a - prev[1] if prev else 9.9
        if prev is not None and gap <= 0.4 and P1 == P1:
            P0 = med(prev[0], prev[1]); I = P1 - P0
            if P0 == P0 and abs(I) >= 50:
                m0 = 0.5 * (prev[0] + prev[1]); m1 = 0.5 * (a + b)
                w = (ts >= m0) & (ts <= m1); t = ts[w]; pr = (c[w] - P0) / I
                bridge = bool(np.isfinite(pr).all())
                def first(th):
                    k = np.where(np.isfinite(pr) & (pr >= th))[0]
                    return float(t[k[0]] - a) if len(k) else np.nan
                on = np.where((ts >= a) & np.isfinite(c))[0]
                r_on = float(1 - (c[on[0]] - P0) / I) if len(on) and ts[on[0]] < a + 0.1 else np.nan
                e = (ts >= a) & (ts <= a + 0.15) & np.isfinite(c)
                over = float(np.max((c[e] - P0) / I) - 1) if e.sum() >= 5 else np.nan
                t10, t50, t90 = first(0.1), first(0.5), first(0.9)
                rows.append(dict(kind='pair', I=float(I), up=I > 0, r_on=r_on, t10=t10, t50=t50, t90=t90,
                                 dur=(t90 - t10) if bridge else np.nan, over=over, bridge=bridge, gapc=u['phones'][0][2] if False else None))
        elif prev is None or gap > 0.4:
            if P1 == P1:
                on = np.where((ts >= a) & (ts <= b) & np.isfinite(c))[0]
                if len(on) >= 10:
                    t0 = ts[on[0]]; cc = c[on]; tt = ts[on]
                    off = float(np.median(cc[tt < t0 + 0.03]) - P1)
                    ok = np.abs(cc - P1) < 30; st = np.nan
                    for j in range(len(ok) - 10):
                        if ok[j:j + 10].all(): st = float(tt[j] - t0); break
                    rows.append(dict(kind='fresh', off=off, settle=st))
        prev = (a, b, p)
    return rows


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for src in sys.argv[1:]:
        R = []
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] != 'sung': continue
            try: R += [dict(r, singer=u['singer']) for r in one(u)]
            except Exception: pass
        d = pd.DataFrame(R); d.to_parquet(os.path.join(OUT, 'trans_%s.parquet' % src.replace(':', '_')))
        P = d[d.kind == 'pair'].copy(); F = d[d.kind == 'fresh']
        P['size'] = pd.cut(P.I.abs(), [50, 150, 250, 400, 2400], labels=['50-150', '150-250', '250-400', '400+'])
        print('==', src, 'pairs', len(P), 'bridged', round(P.bridge.mean(), 2), 'fresh', len(F))
        print(P.groupby(['up', 'size']).agg(n=('I', 'size'), r_on=('r_on', 'median'), t10=('t10', 'median'), t50=('t50', 'median'),
                                             t90=('t90', 'median'), dur=('dur', 'median'), over=('over', 'median')).round(3).to_string())
        print('fresh: onset offset median %.0f c [q10 %.0f q90 %.0f], settle median %.3f s' % (F.off.median(), F.off.quantile(0.1), F.off.quantile(0.9), F.settle.median()))
