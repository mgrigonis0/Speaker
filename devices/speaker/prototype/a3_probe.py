"""a3 (runs/a3, plan revision 11): where each phrase's voice starts, and the burst of a phrase-initial p t k. Measuring only.

    python3 a3_probe.py starts <tag> [--women]   our voice onset re t_voice (the ear's own detector: Praat at the control
                                                 rate, floor 70, ceiling the singer's, first run of >= 3 voiced frames),
                                                 class median by the first phone; t_voice = the first label, or the label
                                                 after a phrase-initial h (human_bench). Validated on a2_0 (a2's note:
                                                 vowel -66, nasal -66, glide / liquid -66, voiced fricative -76, b d g -56,
                                                 after h -121 ms) -> runs/a3/starts_<tag>.json
    python3 a3_probe.py bursts <A> <B>           phrase-initial p t k: the burst (3-8 kHz, 0-10 ms after our own release,
                                                 detector C) re the file's vowels, and the first phone's distance, B - A
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, score as SC, v2
from a1_probe import _cls, rel_alt

OUT = os.path.join(bench.RUNS, 'a3'); os.makedirs(OUT, exist_ok=True)


def starts(tag, women=False):
    import parselmouth
    R = {}
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag)
        if not os.path.exists(os.path.join(HB.REN, fn + '.wav')): continue
        J, seg = Y.load(fn)
        sr, x = HB.read_wav(os.path.join(HB.REN, fn + '.wav'))
        p = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=1.0 / v2.CPS, pitch_floor=70, pitch_ceiling=HB.f0_hi(f))
        t_on = SC.voice_onset(p.selected_array['frequency'], 1.0 / (p.xs()[1] - p.xs()[0]))
        tv = seg[1][0] if seg[0][2] == 'hh' and len(seg) > 1 else seg[0][0]
        c = 'after h' if seg[0][2] == 'hh' else _cls(seg[0][2])
        R.setdefault(c, []).append(dict(fn=fn, d=None if t_on is None else (t_on + p.xs()[0] - tv) * 1000, rise=J.get('rise')))
    json.dump(R, open(os.path.join(OUT, 'starts_%s%s.json' % (tag, '_women' if women else '')), 'w'))
    print('%s: our voice onset re t_voice, ms (median, [p25 p75], n)' % tag)
    for c, g in sorted(R.items(), key=lambda kv: -len(kv[1])):
        d = [r['d'] for r in g if r['d'] is not None]
        print('  %-20s n %2d  %+6.0f  [%+5.0f %+5.0f]  none %d' % (c, len(g), np.median(d), *np.percentile(d, [25, 75]), len(g) - len(d)))


def bursts(A, B):
    TA = json.load(open(os.path.join(bench.RUNS, A, 'table.json'))); TB = json.load(open(os.path.join(bench.RUNS, B, 'table.json')))
    first = {}
    for ta, tb in zip(TA, TB):
        assert ta['ph'] == tb['ph']
        k = tb['fn'][:-len(B) - 1]
        if k not in first: first[k] = (ta, tb)
    print('phrase-initial p t k, %s -> %s: burst 3-8 kHz dB re the vowels (0-10 ms after our release) | first phone distance' % (A, B))
    db, dd = [], []
    for f, i in bench.FULL:
        fa, fb = bench.fn_of(f, i, A), bench.fn_of(f, i, B)
        if not (os.path.exists(os.path.join(HB.REN, fa + '.wav')) and os.path.exists(os.path.join(HB.REN, fb + '.wav'))): continue
        J, seg = Y.load(fb); a, b, p = seg[0]
        if p not in ('p', 't', 'k'): continue
        L = []
        for fn in (fa, fb):
            sr, x = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); S = Y.Sig(x, sr, seg)
            tr = rel_alt(S, a, b)[1]; L.append((S.db(S.band(3000, 8000), tr, tr + 0.01), tr - a))
        k = fb[:-len(B) - 1]
        d1 = (first[k][1]['ours_man1'] - first[k][0]['ours_man1']) if k in first else float('nan')
        db.append(L[1][0] - L[0][0]); dd.append(d1)
        print('  %-14s p%02d %-2s  burst %6.1f -> %6.1f (%+5.1f)  release at %3.0f / %3.0f ms of the label   first phone %+5.2f dB'
              % (f, i, p, L[0][0], L[1][0], L[1][0] - L[0][0], 1000 * L[0][1], 1000 * L[1][1], d1))
    print('  n %d: burst %+.2f +- %.2f dB; first phone worse by > 1 dB: %d' % (len(db), np.mean(db), np.std(db) / np.sqrt(len(db)), int((np.array(dd) > 1).sum())))


if __name__ == '__main__':
    if sys.argv[1] == 'starts': starts(sys.argv[2], '--women' in sys.argv)
    if sys.argv[1] == 'bursts': bursts(sys.argv[2], sys.argv[3])
