"""st4-b probe (runs/st4b): inside a voiced stop's hold, do the folds stop (the oral pressure catches up with the lungs:
compliance / expansion volume) or keep vibrating while too little sound leaves (radiation)? Nothing in the body changes.

    python3 st4b_probe.py [n_phrases]     -> research/runs/st4b/hold_probe.json and a table

For every b d g hold (label >= 40 ms) in the first n phrases holding one: the glottal flow's AC (p95 - p5 over 10 ms
windows) at 15-30 ms, 30-50 ms and 50 ms - label end into the hold, re the same phrase's vowels' median AC; and the
radiated level (0.1-5 kHz) in the same windows re the vowels. One render per phrase, the bench's own settings, the ear's
passes off (pitch a few cents off: irrelevant to whether the folds move). V2_EXPSEAL / V2_EXP from the environment.
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, score as SC, v2
from scipy.signal import butter, sosfiltfilt

WIN = ((0.015, 0.030), (0.030, 0.050), (0.050, None))


def one(name, idx):
    t0, t1, seg = HB.phrases(name)[idx]; cps = v2.CPS
    sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
    f_man = HB.pitch_track(x, sr, t0, t1, cps, hi=HB.f0_hi(name)); i0 = int(HB.LEAD * cps)
    real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try: art = SC.build([], cps, pitch=((i0 + np.arange(len(f_man))) / cps, f_man))
    finally: SC.timeline = real
    nf = len(art['lens']); f0 = np.full(nf, f_man[0]); n = min(len(f_man), nf - i0); f0[i0:i0 + n] = f_man[:n]; f0[i0 + n:] = f_man[n - 1]
    areas = np.asarray(art['aopen'], float); N = int(nf / cps * v2.FS)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    Pl = SC.breath(f0, cps, N)
    y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']),
                         SC.pitch_command(f0, areas, art['lens'], cps), Pl, teeth=art['teeth'], holds=hv)
    off = HB.LEAD - seg[0][0]
    lf = sosfiltfilt(butter(4, [100, 5000], 'band', fs=44100, output='sos'), np.asarray(y, float)) ** 2
    def ac(a, b):
        u = ug[int(a * v2.FS):int(b * v2.FS)]; w = int(0.01 * v2.FS)
        return np.median([np.percentile(u[k:k + w], 95) - np.percentile(u[k:k + w], 5) for k in range(0, max(1, len(u) - w), w)]) if len(u) > w else np.nan
    lev = lambda a, b: np.mean(lf[int(a * 44100):int(b * 44100)])
    V = [(a + off, b + off) for a, b, p in seg if p in HB.VOWELS and b - a > 0.08]
    acv = np.median([ac(a + 0.02, b - 0.02) for a, b in V]); lv = np.median([lev(a, b) for a, b in V])
    out = []
    for a, b, p in seg:
        if p in ('b', 'd', 'g') and b - a >= 0.04:
            a += off; b += off; r = dict(p=p, phrase='%s p%02d' % (name, idx), dur=round(1000 * (b - a)), vref=float(10 * np.log10(lv + 1e-30)))
            for k, (u, w) in enumerate(WIN):
                e = b if w is None else min(b, a + w)
                if a + u >= e: continue
                r['ac%d' % k] = float(ac(a + u, e) / acv); r['db%d' % k] = float(10 * np.log10(lev(a + u, e) / lv + 1e-12)); r['abs%d' % k] = float(10 * np.log10(lev(a + u, e) + 1e-30))
                r['pl%d' % k] = float(np.mean(Pl[int((a + u) * v2.FS):int(e * v2.FS)]) / v2.CMH2O)
            out.append(r)
    return out


if __name__ == '__main__':
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    pick = []
    for f, i in bench.FULL:
        seg = HB.phrases(f)[i][2]
        if any(p in ('b', 'd', 'g') and b - a >= 0.04 for a, b, p in seg): pick.append((f, i))
    R = []
    for f, i in pick[:nmax]:
        R += one(f, i); print('.', end='', flush=True)
    print()
    tag = os.environ.get('ST4B_TAG', 'base')
    d = os.path.join(bench.RUNS, 'st4b'); json.dump(R, open(os.path.join(d, 'hold_probe_%s.json' % tag), 'w'), indent=1)
    print('%s: %d b d g holds; median glottal AC re the vowels / radiated 0.1-5 kHz dB re the vowels, by window into the hold' % (tag, len(R)))
    for k, (u, w) in enumerate(WIN):
        g = [r for r in R if 'ac%d' % k in r]
        print('  %2.0f-%s ms: n %2d  AC %.2f (holds with AC < 0.2: %2d)  level %+6.1f dB  lungs %.1f cmH2O' % (
            1000 * u, 'end' if w is None else '%.0f' % (1000 * w), len(g), np.median([r['ac%d' % k] for r in g]),
            sum(r['ac%d' % k] < 0.2 for r in g), np.median([r['db%d' % k] for r in g]), np.median([r['pl%d' % k] for r in g])))
