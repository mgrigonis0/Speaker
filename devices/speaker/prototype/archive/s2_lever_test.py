"""S2x: one-at-a-time lever test against the S2w target (NAQ ~0.13 at 5.7 cmH2O, ~0.15-0.19 soft, ~0.10 loud,
-0.005 per dB) and the kazoo criterion (radiated 4.5-8 kHz band brightening <= ~0.5 dB per dB of level).

Variants (each changes one thing from the singer config: layered cover, CT 0.3, LCA = IA 0.5, TA schedule):
  base
  add0.4, add0.3   adduction LCA = IA 0.4 / 0.3 (wider posterior/vocal-process gap: "flow" phonation)
  ta_half          firmness schedule x 0.5
  colk_half        collision stiffness x 0.5
  conv2            medial surface convergence (x01 - x02) x 2
  ke0              no pressure recovery at the glottal exit (jet fully dissipated; flow side of the orifice)
NAQ is computed on the model's glottal flow (4 kHz low-pass; = IAIF on the radiated sound within 10 %, S2w).
Usage (from prototype/): python3 s2_lever_test.py
"""
import sys, json, inspect, textwrap; sys.path.insert(0, '.')
import numpy as np
from numba import njit
import s2_suite as T, phys_glottis as G, glottis_posture as GP, singer as S
from s2_closing_shape import lp, cycles
import iaif as I

FS = T.FS
BANDS = [(4500, 8000), (5200, 6600)]


def _sim_ke0():
    src = textwrap.dedent(inspect.getsource(G.simulate_bcm.py_func))
    src = '\n'.join(l for l in src.split('\n') if not l.lstrip().startswith('@'))
    src = src.replace('def simulate_bcm(', 'def simulate_bcm_ke0(', 1)
    old = '                    ke = 2.0 * (ga / Ae) * (1.0 - ga / Ae)\n'
    assert src.count(old) == 1
    src = src.replace(old, '                    ke = 0.0\n', 1)
    ns = dict(G.__dict__); exec(compile(src, 'ke0', 'exec'), ns)
    return njit(cache=False)(ns['simulate_bcm_ke0'])


SIM_KE0 = None


def bands(y, fs):
    X = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2; f = np.fft.rfftfreq(len(y), 1 / fs)
    ref = 10 * np.log10(X[(f > 80) & (f < 1000)].sum())
    return [10 * np.log10(X[(f >= a) & (f < b)].sum()) - ref for a, b in BANDS]


def run(P, var):
    global SIM_KE0
    n = int(0.8 * FS)
    ta = float(S.ta_of(P)) * (0.5 if var == 'ta_half' else 1.0)
    add = float(var[3:]) if var.startswith('add') else float(S.POSTURE['LCA'])     # base = the singer's posture
    post = dict(LCA=add, IA=add, PCA=0.0, TA=ta)
    prm, ach = T.prm_for(n, 0.3, post)
    if var == 'conv2':
        prm[:, 13] = prm[:, 14] + 2.0 * (prm[:, 13] - prm[:, 14])
    colk = S.COLK * (0.5 if var == 'colk_half' else 1.0)
    A, k = T.arr, T.keys
    f = G.simulate_bcm
    if var == 'ke0':
        SIM_KE0 = SIM_KE0 or _sim_ke0(); f = SIM_KE0
    y, Ug, Ag, Ps, c1, c2 = f(A['A'], A['dx'], A['wall'], A['S'], A['wm'], A['wr'], A['wk'], A['bl'], A['br'], A['bt'],
                              A['bA'], A['blen'], n, k['glottis_b'], P * G.CMH2O * T.ramp(n), prm, T.CD,
                              np.full(n, ach), colk, 1.0, S.TRI, 1, T.DCFIX)[:6]
    s = int(0.35 * FS); ug = Ug[s:]
    if np.std(ug) < 1.0:
        return dict(oscillates=False)
    b, T0 = cycles(lp(ug, 1100.0))
    m = I.pulse_measures(lp(ug, 4000.0), FS, FS / T0); m['mfdr'] = float(np.median(-np.diff(lp(ug, 4000.0)).min() * FS))
    yy = G.to44(y[s:]); lev = 10 * np.log10(np.mean(yy ** 2))
    return dict(oscillates=True, F0=round(FS / T0, 1), naq=round(m['naq'], 3), mfdr=round(m['mfdr'] / 1e3),
                mean_flow=round(float(ug.mean())), level=round(lev, 1), bands=[round(v, 1) for v in bands(yy, 44100)],
                cq=round(float(np.mean((c1[s:] > 0) | (c2[s:] > 0))), 2))


def main():
    VARS = sys.argv[1:] or ['base', 'add0.4', 'add0.3', 'ta_half', 'colk_half', 'conv2', 'ke0']
    R = {}
    for v in VARS:
        r = {str(P): run(P, v) for P in (4.0, 5.7, 10.0)}
        if all(x['oscillates'] for x in r.values()):
            lv = [r[k]['level'] for k in r]; nq = [r[k]['naq'] for k in r]
            br = [r[k]['bands'][0] - r[k]['level'] * 0 for k in r]
            # brightening: band level re 80-1000 Hz per dB of overall level, 5.7 -> 10 cmH2O
            d_lev = r['10.0']['level'] - r['5.7']['level']
            r['brightening_dB_per_dB'] = round((r['10.0']['bands'][0] - r['5.7']['bands'][0]) / d_lev, 2) if d_lev > 0.5 else None
            r['naq_slope_per_dB'] = round(float(np.polyfit(lv, nq, 1)[0]), 4)
        R[v] = r
        s = ' | '.join(f"{P}: F0 {r[P]['F0']} NAQ {r[P]['naq']} MFDR {r[P]['mfdr']} flow {r[P]['mean_flow']} lev {r[P]['level']} CQ {r[P]['cq']}"
                       if r[P]['oscillates'] else f'{P}: no osc' for P in ('4.0', '5.7', '10.0'))
        print(f"{v:10s} {s} || bright {r.get('brightening_dB_per_dB')} dB/dB, NAQ slope {r.get('naq_slope_per_dB')}", flush=True)
    out = '../renders/s2x_lever_test.json' if not sys.argv[1:] else '../renders/s2x_adduction_sweep.json'
    json.dump(R, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
