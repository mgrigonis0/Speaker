"""S2 pass suite on the fold configuration the singer actually uses: five-muscle posture (glottis_posture) for
the vocal-process gap and posterior opening, Titze & Story (2002) strain rule, body-cover folds in slices
(tri = 2), sung /a/ (vt_model.sung, singer's lower tract), inside the S1 network.
Criteria: research/notes/engine-architecture.md, stage S2. Writes ../renders/s2_suite[_<tag>].json.
Usage: python3 s2_suite.py [dcfix 0|1] [tag]"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
import glottis_posture as GP
import vt_model as V

FS = G.FS_INT; CD = 16


# ramp() and metrics() as in s2_tests.py (copied: importing s2_tests loads the old engine's shape cache)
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


A_SUNG, L_SUNG = V.sung('aa')
arr, keys = G.build(A_SUNG, L_SUNG)
DCFIX = 1.0
import singer as SG     # the singer's configuration: TRI, COLK, ta_of (firmness schedule)
POST = dict(SG.POSTURE)                                # singer.POSTURE (TA follows singer.ta_of in sweeps)


def prm_for(n, ct=0.3, post=POST):
    s = GP.fold_setting(dict(post, CT=ct))
    nc = n // CD + 1
    prm = G.ts_rules(np.full(nc, ct), np.full(nc, post['TA']), np.full(nc, post['LCA']), (0.0, 0.0))
    prm[:, 13] = s['x0'][0]; prm[:, 14] = s['x0'][1]
    return prm, s['ach']


def sim(Pl, ct=0.3, post=POST, a=None, colk=None, tri=None):
    a = (arr, keys) if a is None else a
    colk = SG.COLK if colk is None else colk; tri = SG.TRI if tri is None else tri
    n = len(Pl); prm, ach = prm_for(n, ct, post)
    A = a[0]
    r = G.simulate_bcm(A['A'], A['dx'], A['wall'], A['S'], A['wm'], A['wr'], A['wk'], A['bl'], A['br'], A['bt'],
                       A['bA'], A['blen'], n, a[1]['glottis_b'], np.asarray(Pl, float), prm, CD, np.full(n, ach),
                       colk, 1.0, tri, 1, DCFIX)
    return r, ach


def steady(P, ct=0.3, post=POST, dur=0.6, a=None):
    n = int(dur * FS)
    (out, Ug, Ag, Ps, c1, c2), ach = sim(P * G.CMH2O * ramp(n), ct, post, a)
    m = metrics(out, Ug, Ag, Ps, ach)
    if m.get('oscillates'):
        s = slice(int(0.3 * FS), n)
        m['contact_quotient'] = round(float(np.mean((c1[s] > 0) | (c2[s] > 0))), 3)
    return m


def threshold(ct=0.3, post=POST):
    dur = 4.0; n = int(dur * FS); t = np.arange(n) / FS
    Pl = np.where(t < 2.0, 10.0 * t / 2.0, 10.0 * (4.0 - t) / 2.0) * G.CMH2O
    (out, Ug, Ag, Ps, c1, c2), ach = sim(Pl, ct, post)
    hop = int(0.01 * FS); env = []
    for i in range(0, n - 2 * hop, hop):
        seg = Ag[i:i + 2 * hop]; env.append((Ps[i:i + 2 * hop].mean() / G.CMH2O, seg.max() - seg.min()))
    env = np.array(env); ref = np.max(env[:, 1])
    up = env[: len(env) // 2]; dn = env[len(env) // 2:]
    on = up[np.argmax(up[:, 1] > 0.1 * ref), 0]
    off = dn[np.nonzero(dn[:, 1] > 0.1 * ref)[0][-1], 0]
    return dict(onset=round(float(on), 2), offset=round(float(off), 2))


def slope(x, y):
    return float(np.polyfit(x, y, 1)[0])


def main():
    R = dict(config=dict(posture=POST, tract='vt_model.sung(aa)', tri=2, dcfix=DCFIX))
    R['config'].update(tri=SG.TRI, colk=SG.COLK, ta_schedule=[SG.TA_SCHED_P, SG.TA_SCHED])
    R['threshold'] = threshold(post=dict(POST, TA=float(SG.ta_of(3.5))))
    print('threshold', R['threshold'], flush=True)
    sw = {}
    for P in (3, 4, 5, 6, 7, 8, 10, 13):
        sw[P] = steady(P, post=dict(POST, TA=float(SG.ta_of(P)))); print('P', P, sw[P], flush=True)
    R['pressure_sweep'] = sw
    osc = [(P, m) for P, m in sw.items() if m.get('oscillates')]
    Ps = np.array([m['psub_cmH2O'] for P, m in osc]); f0 = np.array([m['f0'] for P, m in osc])
    spl = np.array([m['spl_30cm'] for P, m in osc]); amax = np.array([m['Ag_max'] for P, m in osc])
    on = R['threshold']['onset']
    ok = Ps > on * 1.2
    R['f0_per_cmH2O'] = round(slope(Ps, f0), 2)
    R['spl_per_doubling_psub'] = round(slope(np.log2(Ps), spl), 2)
    R['spl_per_doubling_excess'] = round(slope(np.log2(Ps[ok] - on), spl[ok]), 2) if ok.sum() > 2 else None
    R['area_max_exponent'] = round(slope(np.log(Ps), np.log(amax)), 2)       # 1 = linear growth
    add = {}
    for lca in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        for ta in (0.1, 0.2, 0.4, 0.6):
            m = steady(7.0, post=dict(LCA=lca, IA=lca, PCA=0.0, TA=ta), dur=0.5)
            add[f'LCA{lca}_TA{ta}'] = {k: m.get(k) for k in ('oscillates', 'f0', 'contact_quotient', 'closed_quotient',
                                                             'h1_h2', 'mean_flow', 'ac_flow', 'spl_30cm')}
            print('adduction', lca, ta, add[f'LCA{lca}_TA{ta}'], flush=True)
    R['adduction_sweep_7cmH2O'] = add
    R['adduction_phonates'] = f"{sum(v['oscillates'] for v in add.values())}/{len(add)}"
    # flow skewing vs epilarynx: widen the first 3 cm to 1.2 cm^2 (the old fitted shapes' value)
    A2 = np.array(A_SUNG, float).copy(); k = int(round(3.0 / (L_SUNG / len(A2))))
    A2[:k] = np.maximum(A2[:k], 1.2)
    wide = G.build(A2, L_SUNG)
    p7 = dict(POST, TA=float(SG.ta_of(7.0)))
    R['skewing'] = dict(mri_epilarynx=steady(7.0, post=p7)['speed_quotient'], wide_epilarynx=steady(7.0, post=p7, a=wide)['speed_quotient'])
    print('skewing', R['skewing'])
    return R


if __name__ == '__main__':
    if len(sys.argv) > 1:
        DCFIX = float(sys.argv[1])
    tag = sys.argv[2] if len(sys.argv) > 2 else ''
    R = main()
    json.dump(R, open(os.path.join(HERE, '..', 'renders', f's2_suite{"_" + tag if tag else ""}.json'), 'w'), indent=1, default=float)
    print({k: v for k, v in R.items() if k not in ('pressure_sweep', 'adduction_sweep_7cmH2O')})


def mask_flow_metrics(Ug, f_lp=1100.0, t0=0.3):
    """flow measures as a Rothenberg-mask / inverse-filter study sees them: zero-phase low-pass at ~1.1 kHz
    (the circumferentially vented mask is flat to roughly 1 kHz), then AC flow (max-min), minimum ("DC") flow,
    mean flow, MFDR (L/s^2) and flow open quotient (fraction of the cycle above min + 30 % of AC)"""
    from scipy.signal import butter, sosfiltfilt
    u = sosfiltfilt(butter(4, f_lp, fs=FS, output='sos'), Ug)[int(t0 * FS):]
    du = np.diff(u) * FS
    ac = u.max() - u.min()
    return dict(ac=round(float(ac), 1), min=round(float(u.min()), 1), mean=round(float(u.mean()), 1),
                mfdr_Ls2=round(float(-du.min()) / 1000.0, 0), oq=round(float(np.mean(u > u.min() + 0.3 * ac)), 2))
