"""sp4: consonant points per sex and phone: median across speakers of each speaker's median [q1 q3], for speech, real
singers and ours. Only phones with 4+ speakers in a set are shown for it.
    python3 -I summ.py [ours_TAG ...]  -> table (and summ.txt)"""
import os, sys, pickle
import numpy as np
D = '/home/claude/data/sp4'; FEAT = ['dur', 'closure', 'burst', 'vot', 'noise', 'centroid', 'rise', 'fall', 'level']


def table(R, key='ph'):
    T = {}
    for r in R: T.setdefault((r['sex'], r[key]), {}).setdefault(r['spk'], []).append(r)
    out = {}
    for k, S in T.items():
        if len(S) < int(os.environ.get('SUMM_MIN', '4')): continue
        row = {'n_spk': len(S)}
        for f in FEAT:
            v = [np.nanmedian([r.get(f, np.nan) for r in rs]) for rs in S.values()]; v = np.array([x for x in v if np.isfinite(x)])
            if len(v) >= int(os.environ.get('SUMM_MIN', '4')): row[f] = (np.median(v), np.percentile(v, 25), np.percentile(v, 75))
        out[k] = row
    return out


if __name__ == '__main__':
    sets = ['speech', 'real'] + sys.argv[1:]
    T = {s: table(pickle.load(open('%s/%s.pkl' % (D, s), 'rb'))) for s in sets}
    keys = sorted(set(k for k in T['real']) | set(k for s in sets[2:] for k in T[s]))
    lines = []
    for k in keys:
        for f in FEAT:
            cells = []
            for s in sets:
                v = T[s].get(k, {}).get(f)
                cells.append('%7.1f [%6.1f %6.1f]' % v if v else '%23s' % '-')
            if any(c.strip() != '-' for c in cells[1:]):
                lines.append('%-6s %-10s %-8s %s' % (k[0], k[1], f, ' | '.join(cells)))
    head = 'sex    phone      measure  ' + ' | '.join('%-23s' % s for s in sets)
    txt = head + '\n' + '\n'.join(lines); print(txt)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'summ.txt'), 'w').write(txt + '\n')
