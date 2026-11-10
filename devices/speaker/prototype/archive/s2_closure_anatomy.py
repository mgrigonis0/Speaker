"""S2v: what makes the glottal flow fall so fast on closing (layered cover, tri = 5).

Runs an instrumented copy of phys_glottis.simulate_bcm (source patched at import; the engine file is untouched)
that also records, per sample: supraglottal pressure, membranous and chink flows, each section's narrowest
half-width and each cover layer's contact. Then, per cycle (medians over the steady part):
  1. skew split: the measured flow vs the quasi-steady flow the same area would pass with the *actual*
     transglottal pressure (U_qs = a sqrt(2 dP / (rho (1 - ke)))), and vs the area-only flow with the mean
     pressure. measured ~ U_qs  -> skew comes from the tract's pressure swing (acoustic load);
     measured << U_qs late in closing -> the glottis' own air inertia.
  2. closure anatomy: how long the area takes to close along the fold (first to last section reaching its
     cycle minimum), how fast the narrowest gap moves medially at the moment of MFDR, and which layer
     touches first and how far contact spreads.
Usage (from prototype/): python3 s2_closure_anatomy.py
"""
import sys, json, inspect, textwrap; sys.path.insert(0, '.')
import numpy as np
from numba import njit
from scipy.signal import butter, sosfiltfilt
import s2_suite as T, phys_glottis as G, singer as S

FS = T.FS
NS, NV = G.NSLICE, G.NV


def _build():
    src = textwrap.dedent(inspect.getsource(G.simulate_bcm.py_func))
    src = '\n'.join(l for l in src.split('\n') if not l.lstrip().startswith('@'))
    src = src.replace('def simulate_bcm(', 'def simulate_bcm_diag(', 1)
    a = '    Uf = 0.0; Uc = 0.0\n'
    assert src.count(a) == 1
    src = src.replace(a, a + '    Pe_r = np.zeros(n); Uf_r = np.zeros(n); Uc_r = np.zeros(n)\n'
                             '    xs_r = np.zeros((n, NSLICE)); ct_r = np.zeros((n, NSLICE * NV))\n', 1)
    b = '        if t % rec_every == 0:\n'
    assert src.count(b) == 1
    rec = ('        Pe_r[t] = P[gsup]; Uf_r[t] = Uf; Uc_r[t] = Uc\n'
           '        if tri >= 5.0:\n'
           '            for s in range(NSLICE):\n'
           '                rr = 1.0 - (s + 0.5) / NSLICE\n'
           '                mn = 1e9\n'
           '                for j in range(NV):\n'
           '                    x0 = pr[13] + (pr[14] - pr[13]) * (j + 0.5) / NV\n'
           '                    xi = x0 * rr + y[s * NV + j]\n'
           '                    mn = min(mn, xi)\n'
           '                    ct_r[t, s * NV + j] = 1.0 if xi < 0.0 else 0.0\n'
           '                xs_r[t, s] = mn\n')
    src = src.replace(b, rec + b, 1)
    r = '    return out, Ugr, Agr, Psr, x1r, x2r'
    assert src.count(r) == 1
    src = src.replace(r, r + ', Pe_r, Uf_r, Uc_r, xs_r, ct_r', 1)
    ns = dict(G.__dict__)
    exec(compile(src, 'simulate_bcm_diag', 'exec'), ns)
    return njit(cache=False)(ns['simulate_bcm_diag'])


SIMD = _build()


def run(P, a=None):
    n = int(0.8 * FS); ta = float(S.ta_of(P))
    post = dict(LCA=0.5, IA=0.5, PCA=0.0, TA=ta)
    prm, ach = T.prm_for(n, 0.3, post)
    A, k = (T.arr, T.keys) if a is None else a
    return SIMD(A['A'], A['dx'], A['wall'], A['S'], A['wm'], A['wr'], A['wk'], A['bl'], A['br'], A['bt'],
                A['bA'], A['blen'], n, k['glottis_b'], P * G.CMH2O * T.ramp(n), prm, T.CD, np.full(n, ach),
                S.COLK if hasattr(S, 'COLK') else T.SG.COLK, 1.0, 5.0, 1, T.DCFIX), prm, ach


def lp(x, fc=4000.0):
    return sosfiltfilt(butter(4, fc, fs=FS, output='sos'), x)


def cyc(u):
    from s2_closing_shape import cycles
    return cycles(lp(u, 1100.0))


def mfdr_naq(seg, Tn):
    du = np.diff(seg) * FS; m = -du.min(); ac = seg.max() - seg.min()
    return m, ac / (m * Tn), int(np.argmin(du))


def analyse(P, a=None):
    (out, Ug, Ag, Ps, c1, c2, Pe, Uf, Uc, xs, ct), prm, ach = run(P, a)
    A_, K_ = (T.arr, T.keys) if a is None else a
    s0 = int(0.35 * FS)
    sl = slice(s0, None)
    Ug, Ag, Ps, Pe, Uf, Uc, xs, ct = Ug[sl], Ag[sl], Ps[sl], Pe[sl], Uf[sl], Uc[sl], xs[sl], ct[sl]
    pr = prm[-1]; L = pr[10]; dz = L / NS
    Ae = A_['A'][A_['br'][K_['glottis_b']]]
    ga = np.maximum(Ag - ach, 0.0)
    dP = np.maximum(Ps - Pe, 0.0)
    ke = 2 * (ga / Ae) * (1 - ga / Ae)
    Uqs = ga * np.sqrt(2 * dP / (G.RHO * np.maximum(1 - ke, 1e-3)))
    Uar = ga * np.sqrt(2 * P * G.CMH2O / G.RHO)
    ufl, uql, ual = lp(Uf), lp(Uqs), lp(Uar)
    b, T0 = cyc(Ug)
    rows = []
    for a0, a1 in zip(b[:-1], b[1:]):
        Tn = (a1 - a0) / FS
        mf, nf, imf = mfdr_naq(ufl[a0:a1], Tn)
        mq, nq, _ = mfdr_naq(uql[a0:a1], Tn)
        ma, na, _ = mfdr_naq(ual[a0:a1], Tn)
        i = a0 + imf
        # transglottal pressure at MFDR vs its cycle mean (acoustic loading)
        dpr = dP[i] / max(dP[a0:a1].mean(), 1e-9)
        # closure along the length: time each section reaches its cycle minimum half-width (after the flow peak)
        ip = a0 + int(np.argmax(ufl[a0:a1]))
        tmin = [ip + int(np.argmin(xs[ip:a1, s])) for s in range(NS)]
        closed = [s for s in range(NS) if xs[ip:a1, s].min() <= 0.0]
        zip_ms = (max(tmin[s] for s in closed) - min(tmin[s] for s in closed)) / FS * 1e3 if len(closed) > 1 else 0.0
        # medial speed of the narrowest gap at MFDR (area-weighted mean over open sections), cm/s
        vx = np.gradient(xs[i - 20:i + 21], axis=0)[20] * FS
        op = xs[i] > 0
        v_med = float(-(vx[op] * xs[i][op]).sum() / max(xs[i][op].sum(), 1e-12)) if op.any() else float('nan')
        # contact: first layer to touch in the cycle (0 = inferior), and max fraction of layers in contact
        c = ct[a0:a1].reshape(-1, NS, NV)
        anyc = c.any(axis=1)                     # (time, layer)
        first = [int(np.argmax(anyc[:, j])) if anyc[:, j].any() else 10 ** 9 for j in range(NV)]
        fl = int(np.argmin(first)) if min(first) < 10 ** 9 else -1
        rows.append(dict(T=Tn, naq_flow=nf, naq_qs=nq, naq_area=na, mfdr_flow=mf / 1e3, mfdr_qs=mq / 1e3,
                         mfdr_area=ma / 1e3, dP_at_mfdr_rel=dpr, n_closed=len(closed), zip_ms=zip_ms,
                         zip_frac_T=zip_ms / 1e3 / Tn, v_med=v_med, first_layer=fl,
                         contact_max=float(c.reshape(len(c), -1).mean(axis=1).max()),
                         chink_share_at_mfdr=float(Uc[i] / max(Ug[i], 1e-9)),
                         psup_min_cm=float(Pe[a0:a1].min() / G.CMH2O), psub_max_cm=float(Ps[a0:a1].max() / G.CMH2O)))
    med = {k: round(float(np.median([r[k] for r in rows])), 6 if k == 'T' else 3) for k in rows[0]}
    med['P'] = P; med['F0'] = round(1 / med['T'], 1)
    return med


def main():
    res = {}
    for P in (4.0, 5.7, 7.0, 10.0):
        m = analyse(P); res[str(P)] = m
        print(json.dumps(m), flush=True)
    json.dump(res, open('../renders/s2v_closure_anatomy.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
