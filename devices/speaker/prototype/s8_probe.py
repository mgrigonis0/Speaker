"""S3 after 3b-3's second fit (plan revision 8, runs/s8): what k 1.20 buys over 1.15, vowel by vowel.

  python3 s8_probe.py vowels <tagA> <tagB> [--men]   per-vowel pitch (b2_eval's rule) of two rows, paired, with the
                                                     opening each row recorded -> research/runs/s8/vowels_<A>_<B>.json
  python3 s8_probe.py paired <tagA> <tagB>           per-token distance, paired by class (stored tables only, no render)
Nothing in the body is touched; the rows are bench.py's own.
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, pitch_eval as PE

OUT = os.path.join(bench.RUNS, 's8'); os.makedirs(OUT, exist_ok=True)
CLOSE = {'iy', 'ih', 'uw', 'uh'}


def voiced(seg, T, a, b):
    t, f = T; m = (t >= a + 0.2 * (b - a)) & (t < b - 0.2 * (b - a))
    return int(np.sum(f[m] > 0)) >= 4


def vowels(tag, phrases, women):
    """One record per counted vowel: b2_eval.ev's rule, plus the phrase, the time and the opening the render recorded."""
    R = {}
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag); J, seg = Y.load(fn)
        hi = 2 * HB.f0_hi(f) if women else 500
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        To, Tm = PE.tr(xo, so, hi), PE.tr(xm, sm, hi); D = Y.pitch_diff(seg, To, Tm)
        op = J.get('opening') or []
        for k, (a, b, p) in enumerate(seg):
            if p not in HB.VOWELS or b - a < 0.08 or not voiced(seg, Tm, a, b): continue
            m = (Tm[0] >= a) & (Tm[0] < b) & (Tm[1] > 0); note = float(np.median(Tm[1][m])); c = D.get(('pitch', k))
            o = [q for q in op if a - 0.02 <= q[0] < b - 0.02]    # the vowel targets inside the label (both on the render's clock)
            R['%s_p%02d@%.3f' % (f, i, a)] = dict(song=f.split('_')[2], p=p, note=round(note, 1), dur=round(b - a, 3),
                                                 cents=None if c is None else round(float(c['cents']), 1),
                                                 alpha=max([q[3] for q in o], default=None), f1=max([q[4] for q in o], default=None),
                                                 tgt=[q[1] for q in o])
    return R


def fail(r): return r['cents'] is None or abs(r['cents']) > 50


def rate(R, sel=lambda r: True):
    S = [r for r in R.values() if sel(r)]
    return (len(S), sum(fail(r) for r in S), sum(r['cents'] is None for r in S))


if __name__ == '__main__':
    cmd = sys.argv[1]; men = '--men' in sys.argv; a, b = [x for x in sys.argv[2:] if not x.startswith('--')][:2]
    if cmd == 'vowels':
        ph = bench.FULL if men else bench.FULL_W
        A, B = vowels(a, ph, not men), vowels(b, ph, not men)
        json.dump({a: A, b: B}, open(os.path.join(OUT, 'vowels_%s_%s.json' % (a, b)), 'w'), indent=0)
        fit = lambda r: r['song'] in bench.FIT_SONGS; test = lambda r: r['song'] in bench.TEST_SONGS
        print('%-22s %-18s %-18s' % ('vowels: n, failing, silent', a, b))
        for name, sel in (('all', lambda r: True), ('fit songs', fit), ('test songs', test),
                          ('close vowels', lambda r: r['p'] in CLOSE), ('other vowels', lambda r: r['p'] not in CLOSE)):
            x, y = rate(A, sel), rate(B, sel)
            print('%-22s n %3d  %2d (%4.1f %%) sil %2d   %2d (%4.1f %%) sil %2d' % (name, x[0], x[1], 100 * x[1] / max(1, x[0]), x[2], y[1], 100 * y[1] / max(1, y[0]), y[2]))
        print('by note and vowel type (close = iy ih uw uh): n, failing A, failing B')
        for lo, hi in ((0, 250), (250, 300), (300, 350), (350, 400), (400, 450), (450, 900)):
            L = '%3d-%3d Hz' % (lo, hi)
            for nm, cl in (('close', True), ('other', False)):
                sel = lambda r: lo <= r['note'] < hi and (r['p'] in CLOSE) == cl
                x, y = rate(A, sel), rate(B, sel); L += '   %s n %3d  %2d -> %2d' % (nm, x[0], x[1], y[1])
            print(L)
        ch = [(k, A[k], B[k]) for k in A if k in B and fail(A[k]) != fail(B[k])]
        print('vowels whose verdict differs (%d): key, vowel, note, cents A -> B, opening A -> B, F1 B / note' % len(ch))
        for k, x, y in sorted(ch, key=lambda c: c[1]['note']):
            print('  %-26s %-3s %5.0f Hz  %7s -> %7s   a %s -> %s   %s' % (k, x['p'], x['note'], x['cents'], y['cents'], x['alpha'], y['alpha'],
                                                                         '' if not y['f1'] else 'F1/note %.2f' % (y['f1'] / x['note'])))
        both = [(k, A[k], B[k]) for k in A if k in B and fail(A[k]) and fail(B[k])]
        print('failing in both (%d):' % len(both))
        for k, x, y in sorted(both, key=lambda c: c[1]['note']):
            print('  %-26s %-3s %5.0f Hz  %7s -> %7s   a %s -> %s   %s' % (k, x['p'], x['note'], x['cents'], y['cents'], x['alpha'], y['alpha'],
                                                                         '' if not y['f1'] else 'F1/note %.2f' % (y['f1'] / x['note'])))
        for t, R in ((a, A), (b, B)):
            al = np.array([r['alpha'] for r in R.values() if r['alpha'] is not None])
            print('%s: vowels with a target %d, opened %d (%.0f %%), opened > 0.5 of the way %d, all the way %d; median opening of the opened %.2f' % (
                t, len(al), int((al > 0).sum()), 100 * np.mean(al > 0), int((al > 0.5).sum()), int((al >= 0.999).sum()), float(np.median(al[al > 0])) if (al > 0).any() else 0))
    elif cmd == 'paired':
        def load(t):
            return {(w['fn'][:-(len(t) + 1)], w['ph'], round(w['t'], 3)): w for w in json.load(open(os.path.join(bench.RUNS, t, 'table.json')))}
        A, B = load(a), load(b); rng = np.random.default_rng(0)
        song = lambda k: k[0].split('_')[3]
        print('%s -> %s, per token (ours - singer 1), paired' % (a, b))
        for name, sel in [(c, (lambda k, c=c: HB.CLASS.get(k[1]) == c)) for c in bench.CLASSES] + [
                ('vowel, fit', lambda k: HB.CLASS.get(k[1]) == 'vowel' and song(k) in bench.FIT_SONGS),
                ('vowel, test', lambda k: HB.CLASS.get(k[1]) == 'vowel' and song(k) in bench.TEST_SONGS),
                ('all', lambda k: True), ('all, test', lambda k: song(k) in bench.TEST_SONGS)]:
            ks = [k for k in A if k in B and sel(k)]
            if not ks: continue
            x = np.array([A[k]['ours_man1'] for k in ks]); y = np.array([B[k]['ours_man1'] for k in ks]); d = y - x; n = len(ks)
            bs = [np.median(y[j]) - np.median(x[j]) for j in (rng.integers(0, n, n) for _ in range(4000))]
            print('%-13s n %3d  medians %5.2f -> %5.2f (%+.2f, 95 %% %+.2f … %+.2f)   paired mean %+.3f ± %.3f   moved > 0.3 dB: %d (%d better), > 1 dB: %d' % (
                name, n, np.median(x), np.median(y), np.median(y) - np.median(x), *np.percentile(bs, [2.5, 97.5]), d.mean(), d.std() / np.sqrt(n),
                int((abs(d) > 0.3).sum()), int((d < -0.3).sum()), int((abs(d) > 1).sum())))
