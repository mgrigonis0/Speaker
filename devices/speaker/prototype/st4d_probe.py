"""st4-d (runs/st4d, plan revision 10 decision 3): the voiced hold's amount of expansion, fitted as skill.

    python3 st4d_probe.py tokens <tagA> <tagB>     the stop tokens whose distance to the man moved by > 1 dB from A to B
                                                   (stored tables), each with its neighbours and, per window of the stop,
                                                   the level of A, B and the man (renders needed) -> runs/st4d/tokens_<A>_<B>.json
    python3 st4d_probe.py grid <tag> [<tag> ...] [--women]   the fit's objective per row (s10_probe.py voiced's files):
                                                   d + g holds >= 40 ms, mean |ours - man| of the 0.1-1 kHz level in the
                                                   hold's middle third, fit / test songs, with the voiced share
Nothing in the body is touched.
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB
from scipy.signal import butter, sosfiltfilt

OUT = os.path.join(bench.RUNS, 'st4d'); os.makedirs(OUT, exist_ok=True)
STOPS = ('b', 'd', 'g', 'p', 't', 'k')
WINS = ('closing 3-8k', 'hold 3-8k', 'release 3-8k', 'hold 0.1-1k', 'after 0.1-5k')


def levels(path, seg, a, b):
    sr, x = HB.read_wav(path); x = np.asarray(x, float)
    e = lambda lo, hi: sosfiltfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), x) ** 2
    hf, lf, vb = e(3000, 8000), e(100, 5000), e(100, 1000)
    vv = np.median([np.mean(lf[int(u * sr):int(w * sr)]) for u, w, p in seg if p in HB.VOWELS])
    db = lambda s, u, w: max(-60.0, 10 * np.log10(np.mean(s[max(0, int(u * sr)):max(int(u * sr) + 1, int(w * sr))]) / vv + 1e-12))
    c = min(0.015, (b - a) / 3)
    return [db(hf, a, a + c), db(hf, a + c, b - c), db(hf, b - c, b + 0.015), db(vb, a + c, b - c), db(lf, b + 0.015, b + 0.045)]


def tokens(A, B):
    TA = json.load(open(os.path.join(bench.RUNS, A, 'table.json'))); TB = json.load(open(os.path.join(bench.RUNS, B, 'table.json')))
    key = lambda r, tag: (r['fn'][:-len(tag) - 1], round(r['t'], 3), r['ph'])
    KA = {key(r, A): r for r in TA}
    rows = []
    for r in TB:
        k = key(r, B)
        if r['ph'] not in STOPS or k not in KA: continue
        d = r['ours_man1'] - KA[k]['ours_man1']
        if abs(d) <= 1.0: continue
        fb = r['fn']; fa = k[0] + '_' + A; J = json.load(open(os.path.join(HB.REN, fb + '.json')))
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        i = min(range(len(seg)), key=lambda q: abs(seg[q][0] - J['off'] - r['t']) if seg[q][2] == r['ph'] else 9e9)
        if abs(seg[i][0] - J['off'] - r['t']) > 0.02:
            i = min(range(len(seg)), key=lambda q: abs(seg[q][0] - r['t']) if seg[q][2] == r['ph'] else 9e9)
        a, b, p = seg[i]
        L = {w: levels(os.path.join(HB.REN, f + '.wav'), seg, a, b) for w, f in (('A', fa), ('B', fb), ('man', 'hb_%s_p%02d_man' % (J['name'], J['idx'])))}
        rows.append(dict(ph=p, fn=k[0], t=r['t'], dur=b - a, d=d, before=[s[2] for s in seg[max(0, i - 2):i]], after=[s[2] for s in seg[i + 1:i + 3]], **L))
    json.dump(rows, open(os.path.join(OUT, 'tokens_%s_%s.json' % (A, B)), 'w'), indent=1)
    print('%s -> %s: %d stop tokens moved by > 1 dB (%d worse). Per window (%s): A / B / man, dB re the vowels' % (A, B, len(rows), sum(r['d'] > 0 for r in rows), ', '.join(WINS)))
    for r in sorted(rows, key=lambda r: -r['d']):
        print('  %-2s %+5.1f dB  %3.0f ms  %-10s_%-8s %s  | ' % (r['ph'], r['d'], 1000 * r['dur'], ' '.join(r['before']), ' '.join(r['after']), r['fn'][3:]) +
              '  '.join('%4.0f/%4.0f/%4.0f' % (r['A'][j], r['B'][j], r['man'][j]) for j in range(5)))
    W = [r for r in rows if r['d'] > 0]
    if W:
        print('  worse tokens, mean |B - man| - |A - man| per window: ' + '  '.join('%s %+.1f' % (WINS[j], np.mean([abs(r['B'][j] - r['man'][j]) - abs(r['A'][j] - r['man'][j]) for r in W])) for j in range(5)))
        print('  worse tokens, mean B - A per window:                 ' + '  '.join('%s %+.1f' % (WINS[j], np.mean([r['B'][j] - r['A'][j] for r in W])) for j in range(5)))


def grid(tags, women=False):
    print('d + g holds >= 40 ms: mean |ours - man| of the 0.1-1 kHz level in the middle third (median ours - man) | voiced share ours / singer | b: median ours - man | the burst (3-8 kHz peak around the release), median ours - man over b d g')
    for t in tags:
        R = json.load(open(os.path.join(bench.RUNS, 's10', 'voiced_%s%s.json' % (t, '_women' if women else ''))))
        s = '%-12s' % t
        for grp, sel in (('fit', lambda r: r['fit']), ('test', lambda r: not r['fit'])):
            Q = [r for r in R if sel(r) and r['p'] in 'dg']; Bq = [r for r in R if sel(r) and r['p'] == 'b']
            if not Q: continue
            d = np.array([r['ours']['lev'][1] - r['man']['lev'][1] for r in Q])
            A_ = [r for r in R if sel(r)]
            s += '  %s n %2d: %5.1f (%+5.1f) | %.2f / %.2f | b n %d %s | burst b d g %+.1f' % (grp, len(Q), np.abs(d).mean(), np.median(d), np.mean([r['ours']['share'] for r in Q]), np.mean([r['man']['share'] for r in Q]),
                                                                    len(Bq), ('%+.0f' % np.median([r['ours']['lev'][1] - r['man']['lev'][1] for r in Bq])) if Bq else '', np.median([r['ours']['burst'] - r['man']['burst'] for r in A_]))
        print(s)


if __name__ == '__main__':
    a = [x for x in sys.argv[2:] if not x.startswith('--')]
    if sys.argv[1] == 'tokens': tokens(a[0], a[1])
    elif sys.argv[1] == 'grid': grid(a, '--women' in sys.argv)
