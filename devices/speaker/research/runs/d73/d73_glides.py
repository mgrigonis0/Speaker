"""d73: the r colouring a vowel ("party" -> "pur-") and the y glide into oo ("music" -> "meaow-"), model vs a real singer.

Singer: GTSinger EN-Tenor-1 Control_Group (natural singing; statistics only), its phone labels. Model: words sung by
voice.sing, phone times from the plan's events. Formants: Burg LPC (Praat via parselmouth, research only), 5 ms.
  r:  for a vowel + R (heart, hard, dark, start, ...): F3 at the vowel's start (its first 30 %) and its lowest over the
      vowel + r; "r-onset" = when F3 has fallen half way, as a share of the vowel's own duration (0 = the vowel is r-coloured
      from its start, 1 = only at its end)
  y:  for Y + UW (you, music, ...): F2 at the y (its highest in the y's first 60 %), F2 at the oo's end (its last 40 %);
      "arrival" = the time from the y's start until F2 is within 20 % of the way, in ms and as a share of y + oo
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO)
import numpy as np
from scipy.io import wavfile

GTS = os.environ.get('GTS', '/home/claude/data/gtsinger')


def track(y, sr):
    import parselmouth
    fm = parselmouth.Sound(np.asarray(y, float), sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ts = np.array(fm.ts())
    F = np.array([[fm.get_value_at_time(k, t) for k in (1, 2, 3)] for t in ts])
    return ts, F


def r_measure(ts, F, v0, v1, r1):
    m = (ts >= v0) & (ts <= r1); t = ts[m]; f3 = F[m, 2]
    ok = np.isfinite(f3)
    if ok.sum() < 8 or v1 <= v0: return None
    f3 = np.interp(t, t[ok], f3[ok]); f3 = np.convolve(np.r_[f3[0], f3[0], f3, f3[-1], f3[-1]], np.ones(5) / 5, 'valid')
    head = t <= v0 + 0.3 * (v1 - v0)
    fv = np.median(f3[head]); fmin = f3.min()
    if fv - fmin < 150: return dict(onset=np.nan, depth=float(fv - fmin))
    half = fv - 0.5 * (fv - fmin)
    i = np.argmax(f3 < half)
    return dict(onset=float((t[i] - v0) / (v1 - v0)), depth=float(fv - fmin), f3v=float(fv), f3min=float(fmin))


def y_measure(ts, F, y0, y1, u1):
    m = (ts >= y0) & (ts <= u1); t = ts[m]; f2 = F[m, 1]
    ok = np.isfinite(f2)
    if ok.sum() < 8: return None
    f2 = np.interp(t, t[ok], f2[ok]); f2 = np.convolve(np.r_[f2[0], f2[0], f2, f2[-1], f2[-1]], np.ones(5) / 5, 'valid')
    fy = f2[t <= y0 + 0.6 * max(y1 - y0, 0.02)].max(); fu = np.median(f2[t >= u1 - 0.4 * (u1 - y1)])
    if fy - fu < 200: return dict(arrive_ms=np.nan, arrive_share=np.nan, f2y=float(fy), f2u=float(fu))
    i = np.argmax(f2 < fu + 0.2 * (fy - fu))
    return dict(arrive_ms=float((t[i] - y0) * 1000), arrive_share=float((t[i] - y0) / (u1 - y0)), f2y=float(fy), f2u=float(fu),
                y_ms=float((y1 - y0) * 1000), total_ms=float((u1 - y0) * 1000))


def singer():
    R, Y = [], []
    for jf in sorted(glob.glob(os.path.join(GTS, 'English/EN-Tenor-1/Vibrato/*/Control_Group/*.json'))):
        words = json.load(open(jf)); spans_r, spans_y = [], []
        for w in words:
            ph = w['ph']
            for k in range(len(ph) - 1):
                if ph[k].rstrip('012') in ('AA', 'AO', 'EH', 'IH') and ph[k + 1] == 'R':
                    spans_r.append((w['word'], w['ph_start'][k], w['ph_end'][k], w['ph_end'][k + 1]))
                if ph[k] == 'Y' and ph[k + 1].rstrip('012') == 'UW':
                    spans_y.append((w['word'], w['ph_start'][k], w['ph_end'][k], w['ph_end'][k + 1]))
        if not spans_r and not spans_y: continue
        sr, y = wavfile.read(jf[:-5] + '.wav'); y = y.astype(float); y = y.mean(1) if y.ndim > 1 else y
        ts, F = track(y, sr)
        for wd, a, b, c in spans_r:
            m = r_measure(ts, F, a, b, c)
            if m: m['word'] = wd; R.append(m)
        for wd, a, b, c in spans_y:
            m = y_measure(ts, F, a, b, c)
            if m: m['word'] = wd; Y.append(m)
    return R, Y


def model():
    import cfg, v2, voice, lyrics as LY, score as SC
    R, Y = [], []
    for text, notes, kind in [("heart", [(50, 0.8)], 'r'), ("hard", [(50, 0.8)], 'r'), ("dark", [(52, 0.8)], 'r'),
                              ("start", [(50, 0.8)], 'r'), ("party", [(50, 0.4), (55, 0.6)], 'r'), ("far", [(50, 0.8)], 'r'),
                              ("you", [(50, 0.6)], 'y'), ("music", [(50, 0.4), (52, 0.4)], 'y'), ("few", [(50, 0.6)], 'y'),
                              ("use", [(52, 0.6)], 'y'), ("you know", [(50, 0.4), (52, 0.6)], 'y')]:
        art = SC.build(LY.parse(text, notes), v2.CPS)
        y, sr, art2, M = voice.sing(text, notes)
        ts, F = track(y, sr)
        ev = sorted(art['events'], key=lambda e: e[2]); vt = art['vowel_targets']; tot = sum(d for m, d in art['notes'])
        if kind == 'r':
            r = next(e for e in ev if e[1] in ('r', 'R'))
            v0 = max(t for t, v in vt if t < r[2] + 1e-6)
            m = r_measure(ts, F, v0, r[2], r[3])
            if m: m['word'] = text; R.append(m)
        else:
            j = next(e for e in ev if e[1] == 'j')
            nxt = min([e[2] for e in ev if e[2] > j[3] + 1e-6] + [t for t, v in vt if t > j[3] + 0.05] + [tot])
            m = y_measure(ts, F, j[2], j[3], nxt)
            if m: m['word'] = text; Y.append(m)
    return R, Y


def summ(L, keys):
    out = {'n': len(L)}
    for k in keys:
        v = [x[k] for x in L if k in x and np.isfinite(x[k])]
        out[k] = [round(float(np.percentile(v, p)), 3) for p in (25, 50, 75)] if v else None
    return out


if __name__ == '__main__':
    Rs, Ys = singer()
    os.chdir(PROTO)
    Rm, Ym = model()
    out = dict(singer_r=summ(Rs, ('onset', 'depth', 'f3v', 'f3min')), model_r=summ(Rm, ('onset', 'depth', 'f3v', 'f3min')),
               model_r_each=[(x['word'], round(x.get('onset', np.nan), 2), round(x['depth'])) for x in Rm],
               singer_y=summ(Ys, ('arrive_ms', 'arrive_share', 'f2y', 'f2u', 'y_ms', 'total_ms')),
               model_y=summ(Ym, ('arrive_ms', 'arrive_share', 'f2y', 'f2u', 'y_ms', 'total_ms')),
               model_y_each=[(x['word'], round(x.get('arrive_ms', np.nan)), round(x.get('arrive_share', np.nan), 2)) for x in Ym])
    for k, v in out.items(): print(k, json.dumps(v))
    json.dump(out, open(os.path.join(HERE, 'd73_glides.json'), 'w'), indent=1)
