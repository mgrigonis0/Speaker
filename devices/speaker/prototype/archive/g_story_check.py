"""Phase G-a criterion 2/3 (shape check): can the geometric model (reference person's walls, tongue within that person's
MRI postures, lips free) reproduce Story's MRI area functions? Shape compared on normalised length (fraction of the
tract from glottis to lips), log-area rms over the sections above the epilarynx (the epilarynx is a fixed tube here).
Male: Story 1996 (10 vowels) and Story 2008 (11); female: Story 1998 (10 oral vowels) on the female-scaled anatomy.
Pass: median log rms <= 0.35 (male), <= 0.45 (female). No acoustics: this tests the geometry -> area mapping.
Output: renders/g_story_check.json, fig/g_story_check.png."""
import os, json
import numpy as np
from scipy.optimize import minimize
import g_tract as GTR, g_vowels as GV, vt_model as V, g_tongue as GT

HERE = os.path.dirname(os.path.abspath(__file__))


def shape(a, seg, n=60, skip=0.15):
    s = np.r_[0, np.cumsum(seg)]; c = 0.5 * (s[:-1] + s[1:]) / s[-1]
    g = np.linspace(skip, 1, n)
    return np.log(np.interp(g, c, np.maximum(a, 1e-3)))


def fit_shape(A, target, R, mu, Ci, starts, scale=None, lip_th=1.47, epi=GTR.EPI):
    sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
    lo = np.r_[mu - 3 * sd, 0.05, 0.0]; hi = np.r_[mu + 3 * sd, 2.0, 1.5]
    def cost(x):
        x = np.clip(x, lo, hi)
        a, seg = GTR.area_function(A, x[:7], R, x[7], x[8], lip_th=lip_th, scale=scale, epi=epi)
        e = shape(a, seg) - target
        m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        return float(np.mean(e ** 2) + 0.002 * m + 10 * max(0.0, GT.span(x[:7], R) - 1.2 * np.pi))
    best = None
    for s in starts:
        o = minimize(cost, np.clip(s, lo, hi), method='Nelder-Mead', options=dict(maxiter=600, xatol=1e-3, fatol=1e-9))
        if best is None or o.fun < best.fun: best = o
    x = np.clip(best.x, lo, hi)
    a, seg = GTR.area_function(A, x[:7], R, x[7], x[8], lip_th=lip_th, scale=scale, epi=epi)
    return x, float(np.sqrt(np.mean((shape(a, seg) - target) ** 2))), a, seg


def main(only=None):
    out = os.path.join(HERE, '..', 'renders', 'g_story_check.json')
    A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    idx = np.linspace(0, len(P) - 1, 3).astype(int)
    starts = [np.r_[P[i], 0.8, 0.3] for i in idx]
    res = json.load(open(out)) if os.path.exists(out) else {}
    sets = {'story96': [(v, V._A96[i], V.DX) for i, v in enumerate(V.VOWELS96)],
            'story08': [(v, V._A[i], V.VOWEL_DX[v]) for i, v in enumerate(V.VOWELS)]}
    F98 = json.load(open(os.path.join(HERE, 'story98_female.json')))
    sets['story98_f'] = [(k, np.array(a), F98['dx']) for k, a in F98['areas'].items() if not k.endswith('_ct')]
    O = GTR.outer_wall(A); sc = dict(x=GV.FEM['x'], y=GV.FEM['y'], about=(O[-1, 0], O[-1, 1]))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(10, 11))
    for j, (name, items) in enumerate(sets.items()):
        if only and name != only: continue
        fem = name.endswith('_f')
        rows = {}
        for v, a_t, dx in items:
            tgt = shape(np.asarray(a_t), np.full(len(a_t), dx))
            x, e, a, seg = fit_shape(A, tgt, R, mu, Ci, starts, scale=sc if fem else None,
                                     lip_th=GV.FEM['lip_th'] if fem else 1.47,
                                     epi=(GTR.EPI[0] * GV.FEM['y'], GTR.EPI[1]) if fem else GTR.EPI)
            rows[v] = dict(log_rms=round(e, 3), x=x.round(3).tolist())
            g = np.linspace(0.15, 1, 60)
            ax[j].plot(g, np.exp(tgt), 'k-', lw=0.8); ax[j].plot(g, np.exp(shape(a, seg)), '-', lw=1)
            print('%s %-4s log rms %.3f' % (name, v, e), flush=True)
        med = float(np.median([r['log_rms'] for r in rows.values()]))
        lim = 0.45 if fem else 0.35
        res[name] = dict(vowels=rows, median=round(med, 3), limit=lim, pass_=med <= lim)
        ax[j].set_title('%s: median log rms %.2f (limit %.2f)' % (name, med, lim)); ax[j].set_ylabel('cm2')
        print('== %s median %.3f %s' % (name, med, 'PASS' if med <= lim else 'FAIL'), flush=True)
        json.dump(res, open(out, 'w'), indent=1)
    ax[-1].set_xlabel('fraction of tract length (glottis 0 -> lips 1)')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, '..', 'research', 'fig', 'g_story_check_%s.png' % (only or 'all')), dpi=70)


if __name__ == '__main__':
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
