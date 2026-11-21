"""d35: the pitch wobble the user hears. Per vowel stretch (between consonant events, 40 ms trimmed each side): the
detrended F0 standard deviation (cents) and the largest 10 ms step; per voicing offset before a consonant: the F0 fall
in its last 40 ms. Renders the lines with the environment's switches. python3 d35_wobble.py TAG [lines]
(SUITE_SET=3 for the m-lines) -> research/runs/d35/wobble_TAG.json"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr_suite as A, line_probe as LP
tag = sys.argv[1]; lines = sys.argv[2].split(',') if len(sys.argv) > 2 else ['n5', 'm0', 'n2', 'n6']
sh = float(os.environ.get('SUITE_SHIFT', '0'))
res = {}
for ln in lines:
    T, N = A.SUITE[ln]; NN = [(m + sh, d) for m, d in N]
    y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float))
    lo = 440 * 2 ** ((min(m for m, d in NN) - 69) / 12)
    P = parselmouth.Sound(x, int(fs)).to_pitch(time_step=0.005, pitch_floor=max(50, lo / 1.6), pitch_ceiling=lo * 4)
    t = P.xs(); f = P.selected_array['frequency']
    ev = sorted(art['events'], key=lambda e: e[2]); ed = np.r_[0, np.cumsum([d for m, d in art['notes']])]
    tgt = 440 * 2 ** ((np.array([m for m, d in art['notes']])[np.clip(np.searchsorted(ed, t) - 1, 0, len(ed) - 2)] - 69) / 12)
    c = np.where(f > 0, 1200 * np.log2(np.maximum(f, 1) / tgt), np.nan)
    sds, steps, falls = [], [], []
    bounds = [0.0] + [b for e in ev for b in (e[2], e[3])] + [t[-1]]
    for a, b in zip(bounds[0::2], bounds[1::2]):
        s = (t > a + 0.04) & (t < b - 0.04)
        # inside one note only (a note change is not a wobble)
        for i in range(len(ed) - 1):
            ss = s & (t >= ed[i] + 0.03) & (t < ed[i + 1] - 0.03) & np.isfinite(c)
            if ss.sum() < 8: continue
            cc = c[ss]; tt = t[ss]; r = cc - np.polyval(np.polyfit(tt, cc, 1), tt)
            sds.append(r.std()); steps.append(np.abs(np.diff(cc[::2])).max())
    for e in ev:
        s = (t > e[2] - 0.04) & (t < e[2]) & np.isfinite(c)
        if s.sum() >= 4: falls.append(c[s][-1] - c[s][0])
    res[ln] = dict(sd=round(float(np.median(sds)), 1), sd90=round(float(np.percentile(sds, 90)), 1),
                   step90=round(float(np.percentile(steps, 90)), 1), fall_med=round(float(np.median(falls)), 1),
                   fall10=round(float(np.percentile(falls, 10)), 1))
    print(tag, ln, res[ln], flush=True)
m = {k: round(float(np.mean([r[k] for r in res.values()])), 1) for k in next(iter(res.values()))}
print(tag, 'MEAN', m)
json.dump(dict(lines=res, mean=m), open(os.path.join(HERE, '..', 'research', 'runs', 'd35', 'wobble_%s.json' % tag), 'w'), indent=1)
