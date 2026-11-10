"""S2a pass tests: two-mass folds + nonlinear interactive flow + lungs inside the S1 network.
Writes ../renders/s2_tests.json. Criteria from research/notes/engine-architecture.md (S2)."""
import os, sys, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G

FS = G.FS_INT
cache = pickle.load(open(os.path.join(HERE, 'out', 'shape_cache2.pkl'), 'rb'))
shapes = {(k[0], k[1]): v[0] for k, v in cache.items()}
AH = shapes[((640, 1190, 2390), 43)]
LEN = 43 * 0.397
arr, keys = G.build(AH, LEN)
_alt = os.environ.get('S2_TRACT')
if _alt == 'story':
    arr, keys = G.build(G.STORY96_AA, G.STORY96_LEN)


def ramp(n, t_on=0.03):
    return np.minimum(1.0, np.arange(n) / (t_on * FS))


def metrics(out, Ug, Ag, Ps, ach=0.0, t0=0.3):
    s = slice(int(t0 * FS), len(Ug))
    u = Ug[s]; a = Ag[s] - ach; p = Ps[s]
    x = a - a.mean()
    if np.std(x) < 1e-5:
        return dict(oscillates=False, mean_flow=float(np.mean(u)))
    m = min(len(x), 40000)
    ac = np.correlate(x[:m], x[:m], 'full')[m - 1:]
    lo, hi = int(FS / 1000), int(FS / 50)
    lag = lo + int(np.argmax(ac[lo:hi]))
    f0 = FS / lag
    closed = a < 1e-4
    du = np.diff(u) * FS
    # flow pulse skewing: per cycle, rise time / fall time of Ug
    sq = []
    st = int(np.argmin(u[:lag]))                       # cycles start at a flow minimum
    for c in range((len(u) - st) // lag - 1):
        seg = u[st + c * lag:st + (c + 1) * lag]
        i_max = int(np.argmax(seg)); base = seg.min() + 0.1 * (seg.max() - seg.min())
        op = np.nonzero(seg[:i_max] <= base)[0]; cl = np.nonzero(seg[i_max:] <= base)[0]
        if len(op) and len(cl):
            sq.append((i_max - op[-1]) / max(cl[0], 1))
    # radiated pressure at 30 cm: p = rho/(4 pi r) dU/dt  (dyn/cm^2), SPL re 2e-4 dyn/cm^2
    pr = G.RHO / (4 * np.pi * 30.0) * out[s]
    spl = 20 * np.log10(np.sqrt(np.mean(pr ** 2)) / 2e-4)
    y = G.to44(out[s]); fs = 44100
    w = np.hanning(len(y)); Y = np.abs(np.fft.rfft(y * w)); f = np.fft.rfftfreq(len(y), 1 / fs)
    band = lambda f1, f2: 10 * np.log10(np.sum(Y[(f >= f1) & (f < f2)] ** 2) + 1e-30)
    h = lambda k: 20 * np.log10(np.max(Y[(f > k * f0 * 0.9) & (f < k * f0 * 1.1)]) + 1e-30)
    return dict(oscillates=True, f0=round(f0, 1), closed_quotient=round(float(np.mean(closed)), 3),
                mean_flow=round(float(np.mean(u)), 1), ac_flow=round(float(u.max() - u.min()), 1),
                mfdr=round(float(-du.min()), 0), speed_quotient=round(float(np.median(sq)), 2) if sq else None,
                Ag_max=round(float(Ag[s].max()), 3), psub_cmH2O=round(float(p.mean() / G.CMH2O), 2),
                spl_30cm=round(float(spl), 1), tilt=round(band(2000, 5000) - band(80, 1000), 1),
                h1_h2=round(h(1) - h(2), 1))


def go(Pl_cm, q=1.0, xr=0.02, ach=0.0, dur=0.6, A=None, L=None):
    a, k = (arr, keys) if A is None else G.build(A, L)
    n = int(dur * FS)
    out, Ug, Ag, Ps, x1, x2 = G.run(a, k, dur, Pl_cm * G.CMH2O * ramp(n), q, xr, ach)
    return metrics(out, Ug, Ag, Ps, ach)


def main():
    res = {}
    # T1 baseline, /a/, 8 cmH2O
    res['T1_baseline_a_8cmH2O'] = go(8.0)

    # T2 phonation threshold: slow ramp up 0 -> 8 over 2 s, then down; onset/offset where the fold area AC
    # amplitude crosses 10 % of its steady value. Literature: onset ~3-5 cmH2O at comfortable pitch in humans
    # (Titze 1988 theory ~0.2-0.5 kPa; Plant, Freed & Plant 2004), offset lower (hysteresis).
    def threshold():
        dur = 4.0; n = int(dur * FS); t = np.arange(n) / FS
        Pl = np.where(t < 2.0, 8.0 * t / 2.0, 8.0 * (4.0 - t) / 2.0) * G.CMH2O
        out, Ug, Ag, Ps, x1, x2 = G.run(arr, keys, dur, Pl, 1.0, 0.02, 0.0)
        hop = int(0.01 * FS); env = []
        for i in range(0, n - 2 * hop, hop):
            seg = Ag[i:i + 2 * hop]; env.append((Ps[i:i + 2 * hop].mean() / G.CMH2O, seg.max() - seg.min()))
        env = np.array(env); ref = np.max(env[:, 1])
        up = env[: len(env) // 2]; dn = env[len(env) // 2:]
        on = up[np.argmax(up[:, 1] > 0.1 * ref), 0]
        off = dn[np.nonzero(dn[:, 1] > 0.1 * ref)[0][-1], 0]
        return dict(onset_psub_cmH2O=round(float(on), 2), offset_psub_cmH2O=round(float(off), 2),
                    target='onset ~3-5 cmH2O, offset below onset')
    res['T2_phonation_threshold'] = threshold()

    # T3/T4/T7 lung-pressure sweep: SPL per doubling (target 8-9 dB, Titze & Sundberg 1992), F0 per cmH2O
    # (theory 0.5-6 Hz/cmH2O), brightness per dB (VocalSet swell range 0.75-0.99 dB/dB; indicative only:
    # real swells also change adduction)
    sweep = {}
    for p in (4, 6, 8, 11, 16, 22):
        sweep[p] = go(float(p))
    res['T3_pressure_sweep'] = {str(k): v for k, v in sweep.items()}
    osc = [(k, v) for k, v in sweep.items() if v['oscillates']]
    ps = np.array([v['psub_cmH2O'] for k, v in osc]); spl = np.array([v['spl_30cm'] for k, v in osc])
    f0 = np.array([v['f0'] for k, v in osc]); tl = np.array([v['tilt'] for k, v in osc])
    on = res['T2_phonation_threshold']['onset_psub_cmH2O']
    ex = np.clip(ps - 0.8 * on, 0.1, None)
    res['T3_summary'] = dict(
        spl_db_per_doubling_psub=round(float(np.polyfit(np.log2(ps), spl, 1)[0]), 2),
        spl_db_per_doubling_excess=round(float(np.polyfit(np.log2(ex), spl, 1)[0]), 2),
        f0_hz_per_cmH2O=round(float(np.polyfit(ps, f0, 1)[0]), 2),
        tilt_db_per_spl_db=round(float(np.polyfit(spl, tl, 1)[0]), 2),
        target='SPL +8-9 dB/doubling; F0 0.5-6 Hz/cmH2O; tilt/dB 0.75-0.99 (VocalSet swells)')

    # T5 adduction: pressed -> breathy (rest half-width at the posterior end; chink for the breathy settings)
    add = {}
    for xr, ach in ((-0.02, 0.0), (0.0, 0.0), (0.02, 0.0), (0.04, 0.02), (0.07, 0.04)):
        add[f'xr{xr:+.2f}_chink{ach:.2f}'] = go(8.0, xr=xr, ach=ach)
    res['T5_adduction_sweep'] = add

    # T6 tension q -> F0
    res['T6_tension_sweep'] = {f'q{q}': go(8.0, q=q) for q in (0.7, 1.0, 1.4, 2.0)}

    json.dump(res, open(os.path.join(HERE, '..', 'renders', 's2_tests.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
