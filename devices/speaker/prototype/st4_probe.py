"""Step 4 probe (plan step 4, "closing hiss: probe first — time spent at near-closed areas vs measured closing speeds;
10 ms frames suspected"). Plan only: nothing is rendered, nothing in the body changes.

    python3 st4_probe.py plan [--women] [--x 4] [--tag T]   -> research/runs/st4/plan[_women][_T].json and a table
    (settings from the environment, e.g. SPEAKER_VTGT=1 python3 st4_probe.py plan --tag vtgt)

For every stop of the bench lines (b d g p t k, the man's labels through score.build as human_bench.render builds them),
the tract's narrowest cell is followed per 0.1 ms as v2 moves it (each cell monotone-cubic through the plan's frames,
v2.mono_frames' rule), and we read, on the closing side (before contact, A <= A_CONTACT 0.01 cm²) and on the release side:
  t_narrow   ms spent at 0.01 < A_min < 0.10 cm² (where a jet through the gap is noisy: 0.1 cm² is ~1 mm × 1 cm)
  t_mid      ms spent at 0.01 < A_min < 0.50 cm²
  speed      dA/dt at contact (cm²/s; the rate the gap closes as it closes); close_ratio = that rate / its peak in the
             last 50 ms before contact (1 ms smoothing)
at the plan's 10 ms frames and at frames --x times finer (the same geometry and gestures, a finer control rate).
If the 10 ms frames are the cause, t_narrow shrinks at the finer rate. Published reference (not yet compared): connected
speech closing 10-90 % 40-50 ms (MOCHA msak0, score.KIN_EMA); the gesture is anchored at contact (virtual target, M11).
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, score as SC, v2
from scipy.interpolate import PchipInterpolator

STOPS = ('b', 'd', 'g', 'p', 't', 'k')
A_C = SC.A_CONTACT
OUT = os.path.join(bench.RUNS, 'st4'); os.makedirs(OUT, exist_ok=True)


def build(name, idx, cps):
    t0, t1, seg = HB.phrases(name)[idx]
    real = SC.timeline
    SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try:
        art = SC.build([], cps)
    finally:
        SC.timeline = real
    return art


def amin_path(areas, cps, a, b, dt=1e-4):
    """the narrowest cell (lips excluded from nothing; glottis cell 0 excluded) per dt in [a, b]"""
    areas = np.maximum(np.asarray(areas, float), v2.FLOOR)
    tf = np.arange(len(areas)) / cps
    i0, i1 = max(0, int(a * cps) - 3), min(len(areas), int(b * cps) + 4)
    t = np.arange(max(a, tf[i0]), min(b, tf[i1 - 1]), dt)
    P = PchipInterpolator(tf[i0:i1], areas[i0:i1, 1:], axis=0)
    return t, P(t).min(1)


def measure(art, cps):
    out = []
    for k, ph, t_on, t_off, p in art['events']:
        if ph not in STOPS or t_off - t_on < 0.03: continue
        t, A = amin_path(art['aopen'], cps, t_on - 0.12, t_off + 0.12)
        shut = np.nonzero(A <= A_C)[0]
        if not len(shut): out.append(dict(ph=ph, closed=False)); continue
        c0, c1 = shut[0], shut[-1]
        dt = t[1] - t[0]
        cl, op = A[:c0], A[c1 + 1:]
        r = dict(ph=ph, closed=True, contact_ms=1000 * (t[c0] - t_on), release_ms=1000 * (t[c1] - t_off))
        for side, s in (('close', cl[::-1]), ('open', op)):
            # the run of samples next to the closure: until the area first exceeds 0.5 cm²
            s = s[:np.argmax(s >= 0.5)] if (s >= 0.5).any() else s
            r[side + '_narrow'] = 1000 * dt * int(np.sum((s > A_C) & (s < 0.10)))
            r[side + '_mid'] = 1000 * dt * int(np.sum((s > A_C) & (s < 0.50)))
        i = max(1, c0)
        r['close_speed'] = float((A[i - 1] - A[i]) / dt) if c0 > 0 else None
        # the area's closing rate at contact against its peak over the last 50 ms before contact (smoothed 1 ms): people's
        # lips and tongue are near their peak speed at closure (Löfqvist & Gracco 1997, 2002); a path easing into the wall is not
        w = int(0.05 / dt); seg_ = A[max(0, c0 - w):c0 + 1]
        if c0 > 20 and len(seg_) > 20:
            v = -np.convolve(np.diff(seg_) / dt, np.ones(10) / 10, 'same')
            r['close_ratio'] = float(v[-6] / max(v.max(), 1e-9))
        out.append(r)
    return out


def summary(R):
    S = {}
    for ph in STOPS + ('all',):
        g = [r for r in R if r.get('closed') and (ph == 'all' or r['ph'] == ph)]
        if not g: continue
        S[ph] = dict(n=len(g), not_closed=sum(1 for r in R if not r.get('closed') and (ph == 'all' or r['ph'] == ph)),
                     **{k: float(np.median([r[k] for r in g])) for k in ('close_narrow', 'close_mid', 'open_narrow', 'open_mid',
                                                                        'contact_ms', 'release_ms')},
                     close_ratio=float(np.median([r['close_ratio'] for r in g if r.get('close_ratio') is not None] or [np.nan])))
    return S


if __name__ == '__main__':
    women = '--women' in sys.argv
    x = int(sys.argv[sys.argv.index('--x') + 1]) if '--x' in sys.argv else 4
    phrases = bench.FULL_W if women else bench.FULL
    res = {}
    tag = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else ''
    for lab, cps in (('10ms', v2.CPS), ('fine', v2.CPS * x)):
        R = []
        for f, i in phrases:
            R += [dict(r, file=f, phrase=i) for r in measure(build(f, i, cps), cps)]
        res[lab] = dict(cps=cps, summary=summary(R), tokens=R)
    json.dump(res, open(os.path.join(OUT, 'plan%s%s.json' % ('_women' if women else '', '_' + tag if tag else '')), 'w'), indent=1)
    print('closing side / release side, ms at 0.01-0.10 cm² and 0.01-0.50 cm² (median per stop); contact - label onset, release - label end')
    print('%-4s %5s | %-30s | %-30s' % ('', 'n', '10 ms frames', 'frames / %d' % x))
    for ph in STOPS + ('all',):
        a, b = res['10ms']['summary'].get(ph), res['fine']['summary'].get(ph)
        if not a: continue
        f = lambda o: '%5.1f %5.1f | %5.1f %5.1f  %+5.1f %+5.1f' % (o['close_narrow'], o['close_mid'], o['open_narrow'], o['open_mid'],
                                                                o['contact_ms'], o['release_ms'])
        print('%-4s %5d | %s || %s   (not closed %d / %d)  rate at contact / peak %.2f / %.2f' % (ph, a['n'], f(a), f(b),
              a['not_closed'], b['not_closed'], a['close_ratio'], b['close_ratio']))
