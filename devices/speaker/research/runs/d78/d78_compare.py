"""d78: the singers (d78_singers.json) against our two bodies (d78_model_*_today.json): per vowel, medians over a pitch
band (women 55-62 / men 45-52 'low'; women 65-72 / men 55-62 'high'), per singer then over singers (IQR), and ours."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'd78_singers.json')))
NAMES = ['F1', 'F2', 'F3', 'H1H2', 'H1A3', 'CPP']
BANDS = {'female': {'low': (55, 62), 'high': (65, 72)}, 'male': {'low': (45, 52), 'high': (55, 62)}}


def band(d, lo, hi):
    v = [np.array(x[:6], float) for m, x in d.items() if lo <= int(m) <= hi]
    return np.nanmedian(v, 0) if v else None


def table(sex, which):
    lo, hi = BANDS[sex][which]
    singers = [s for s in D if (s.startswith('female') if sex == 'female' else (s.startswith('male') and s != 'male9'))]
    ours = json.load(open(os.path.join(HERE, 'd78_model_%s_today.json' % sex)))
    out = {}
    for v in 'aeiou':
        per = [b for s in singers for b in [band(D[s].get(v, {}), lo, hi)] if b is not None]
        q = np.nanpercentile(per, [25, 50, 75], 0)
        o = band({k: x[:6] for k, x in ours.get(v, {}).items()}, lo, hi)
        out[v] = dict(men=q.round(1).tolist(), ours=None if o is None else np.round(o, 1).tolist(), n=len(per))
    return out


if __name__ == '__main__':
    res = {}
    for sex in ('female', 'male'):
        for which in ('low', 'high'):
            t = table(sex, which); res['%s_%s' % (sex, which)] = t
            print('\n== %s, %s notes %s ==' % (sex, which, BANDS[sex][which]))
            print('vowel ' + ' '.join('%-21s' % n for n in NAMES))
            for v, r in t.items():
                q = np.array(r['men']); o = r['ours']
                print('%s n%-2d ' % (v, r['n']) + ' '.join('%5.0f[%4.0f-%4.0f]/%-5s' % (q[1][j], q[0][j], q[2][j], '-' if o is None else '%.0f' % o[j]) for j in range(6)))
    json.dump(res, open(os.path.join(HERE, 'd78_compare.json'), 'w'), indent=1)
