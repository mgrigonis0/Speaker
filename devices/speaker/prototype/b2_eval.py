"""3b-2 (runs/b2): pitch per vowel, ours - the singer's own track (cents), counting the vowels ours does not voice.

  python3 b2_eval.py <tag> [<tag> ...] [--women]   -> research/runs/b2/eval.json (merged by tag)
A vowel counts when it is >= 80 ms (yardsticks.pitch_diff's rule); "silent" = the singer voices it and ours does not
(fewer than 4 voiced frames in its middle 60 %). Failing = > 50 cents off or silent (P3's measure, on all 64 phrases).
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, pitch_eval as PE

OUT = os.path.join(bench.RUNS, 'b2'); os.makedirs(OUT, exist_ok=True)


def voiced(seg, T, i):
    a, b, p = seg[i]; t, f = T
    m = (t >= a + 0.2 * (b - a)) & (t < b - 0.2 * (b - a))
    return int(np.sum(f[m] > 0)) >= 4


def ev(tag, phrases, women=False):
    R = []
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag)
        try:
            J, seg = Y.load(fn)
        except Exception as e:
            print('  skip', fn, repr(e)[:80]); continue
        hi = 2 * HB.f0_hi(f) if women else 500
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        To, Tm = PE.tr(xo, so, hi), PE.tr(xm, sm, hi)
        D = Y.pitch_diff(seg, To, Tm)
        for k, (a, b, p) in enumerate(seg):
            if p not in HB.VOWELS or b - a < 0.08 or not voiced(seg, Tm, k): continue
            m = (Tm[0] >= a) & (Tm[0] < b) & (Tm[1] > 0); note = float(np.median(Tm[1][m]))
            c = D.get(('pitch', k))
            R.append(dict(song=f.split('_')[2], p=p, note=note, cents=None if c is None else c['cents']))
    return R


def summ(R):
    if not R: return None
    c = np.array([r['cents'] for r in R if r['cents'] is not None]); sil = sum(r['cents'] is None for r in R)
    E = np.abs(c)
    return dict(n=len(R), measured=len(c), silent=sil, median=round(float(np.median(c)), 1), abs_median=round(float(np.median(E)), 1),
                p90=round(float(np.percentile(E, 90)), 1), over50=round(float(np.mean(E > 50)), 3),
                failing=round(float((np.sum(E > 50) + sil) / len(R)), 3))


if __name__ == '__main__':
    women = '--women' in sys.argv; tags = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = os.path.join(OUT, 'eval.json'); S = json.load(open(path)) if os.path.exists(path) else {}
    for tag in tags:
        R = ev(tag, bench.FULL_W if women else bench.FULL, women)
        key = tag + ('_women' if women else '')
        S[key] = dict(all=summ(R), fit=summ([r for r in R if r['song'] in bench.FIT_SONGS]),
                      test=summ([r for r in R if r['song'] in bench.TEST_SONGS]),
                      by_note={'%d-%d' % (lo, hi): summ([r for r in R if lo <= r['note'] < hi]) for lo, hi in ((0, 150), (150, 200), (200, 250), (250, 300), (300, 900))})
        json.dump(S, open(path, 'w'), indent=1)
        a = S[key]['all']
        print('%-14s n %3d silent %2d  median %+5.1f  |.| %4.1f  p90 %5.1f  >50 %4.1f%%  failing %4.1f%%' % (
            key, a['n'], a['silent'], a['median'], a['abs_median'], a['p90'], 100 * a['over50'], 100 * a['failing']), flush=True)
