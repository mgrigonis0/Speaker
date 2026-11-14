"""s5 (listening session 5, the user's "cuts in sound, glitchy / clicky" on the faster closure): where a row clicks and cuts.

    python3 s5_probe.py events <tagA> <tagB> [--women]
A click = a 2 ms frame of the 0.5-10 kHz level more than 12 dB over the median of the 15 ms on each side of it (and within
35 dB of the file's vowels); a cut = the 0.1-5 kHz level falling by more than 20 dB within 6 ms from within 15 dB of the
vowels. Counted per row and for the singer, by the phone under the event -> runs/s5/events_<A>_<B>.json
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y

OUT = os.path.join(bench.RUNS, 's5'); os.makedirs(OUT, exist_ok=True)


def events(S):
    t = S.t; hb = 10 * np.log10(S.band(500, 10000) / S.ref + 1e-12); lb = 10 * np.log10(S.band(100, 5000) / S.ref + 1e-12)
    n = len(t); k = 7; cl, cu = [], []
    for i in range(k + 1, n - k - 1):
        nb = np.median(np.r_[hb[i - k:i - 1], hb[i + 2:i + k + 1]])
        if hb[i] > nb + 12 and hb[i] > -35 and hb[i] >= hb[i - 1] and hb[i] >= hb[i + 1]: cl.append((float(t[i]), float(hb[i] - nb)))
        if lb[i] > -15 and lb[min(i + 3, n - 1)] < lb[i] - 20 and (not cu or t[i] - cu[-1][0] > 0.02): cu.append((float(t[i]), float(lb[i] - lb[min(i + 3, n - 1)])))
    return cl, cu


def where(seg, tt):
    for j, (a, b, p) in enumerate(seg):
        if a - 0.005 <= tt < b + 0.005:
            edge = 'start' if tt < a + 0.02 else ('end' if tt > b - 0.02 else 'middle')
            return p, edge
    return '-', '-'


def run(A, B, women=False):
    rows = {'singer': [], A: [], B: []}; nph = 0
    for f, i in (bench.FULL_W if women else bench.FULL):
        fa = bench.fn_of(f, i, A); J, seg = Y.load(fa); nph += 1
        for key, path in (('singer', 'hb_%s_p%02d_man' % (f, i)), (A, fa), (B, bench.fn_of(f, i, B))):
            sr, x = HB.read_wav(os.path.join(HB.REN, path + '.wav')); S = Y.Sig(x, sr, seg)
            if not hasattr(S, 'ref'):
                br = S.band(100, 5000); S.ref = np.median([np.mean(br[(S.t >= a) & (S.t < b)]) for a, b, p in seg if p in HB.VOWELS])
            cl, cu = events(S)
            for kind, ev in (('click', cl), ('cut', cu)):
                for tt, size in ev:
                    p, e = where(seg, tt); rows[key].append(dict(kind=kind, f=f, i=i, t=tt, size=size, ph=p, edge=e))
    json.dump(rows, open(os.path.join(OUT, 'events_%s_%s.json' % (A, B)), 'w'))
    cls = lambda p: 'vowel' if p in HB.VOWELS else 'p t k' if p in ('p', 't', 'k') else 'b d g' if p in ('b', 'd', 'g') else 'nasal' if p in ('m', 'n', 'ng') else 'fricative' if p in ('s', 'z', 'f', 'v', 'sh', 'zh', 'th', 'dh', 'hh', 'ch', 'jh') else 'glide / liquid' if p in ('w', 'y', 'l', 'r') else 'outside'
    print('%d phrases. events per row (the singer | %s | %s)' % (nph, A, B))
    for kind in ('click', 'cut'):
        print('  %ss: %d | %d | %d' % (kind, *[sum(r['kind'] == kind for r in rows[k]) for k in ('singer', A, B)]))
        for c in ('p t k', 'b d g', 'vowel', 'nasal', 'fricative', 'glide / liquid', 'outside'):
            n = [sum(r['kind'] == kind and cls(r['ph']) == c for r in rows[k]) for k in ('singer', A, B)]
            if max(n): print('     under a %-15s %3d | %3d | %3d      (%s: start %d, middle %d, end %d)' % (c, *n, B, *[sum(r['kind'] == kind and cls(r['ph']) == c and r['edge'] == e for r in rows[B]) for e in ('start', 'middle', 'end')]))
    return rows


if __name__ == '__main__':
    a = [x for x in sys.argv[2:] if not x.startswith('--')]
    run(a[0], a[1], '--women' in sys.argv)
