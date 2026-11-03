"""Phase G-a2 (part): the geometric tongue, tested on real tongue outlines.
Tongue (midsagittal, after Mermelstein 1973's geometry; our parameters, all in cm):
  body  = circle, centre (cx, cy), radius R (anatomy: one R per person);
  root  = straight line from the root point (rx, ROOT_Y) up to its tangent on the body circle (back side);
  blade = straight line from the body circle's front tangent to the blade point (bx, by);
  tip   = straight line from the blade point to the tip (tx, ty) (the tip bends at its own joint: Mermelstein's
          blade / tip).
The contour runs root -> over the body -> blade -> tip. Data: the tongue (class 4) pixels touching the airway in the
Ruthven et al. 2023 masks (g_anatomy.py), above the lowest labelled level. Pass mark (fixed before fitting, G-a.0; the blade / tip must also lie on the outline: model -> outline term):
rms distance from the outline points to the model contour <= 0.20 cm in >= 90 % of frames, R constant per person.
Output: renders/g_tongue_fit.json, fig/g_tongue_fit.png."""
import os, glob, json
import numpy as np
import scipy.io as sio
import scipy.ndimage as nd
from scipy.optimize import least_squares
import g_anatomy as GA

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_Y = 0.3      # cm above the lowest labelled back-wall pixel: where the root line starts
DATA_Y = 1.2      # cm: outline points below this (epiglottis / vallecula hook) are not tongue surface: left out


def tangent(P, C, R, side):
    """tangent point on circle (C, R) from external point P; side +1 / -1 picks the two solutions."""
    d = P - C; L = np.hypot(*d)
    if L <= R: return C + R * d / max(L, 1e-9)
    a = np.arccos(R / L); b = np.arctan2(d[1], d[0])
    t = b + side * a
    return C + R * np.array([np.cos(t), np.sin(t)])


def contour(p, R, n=120):
    cx, cy, rx, bx, by, tx, ty = p
    C = np.array([cx, cy]); Pr = np.array([rx, ROOT_Y]); Pb = np.array([bx, by]); Pt = np.array([tx, ty])
    Tr = tangent(Pr, C, R, -1)           # back tangent (root side): the solution on the posterior side
    Tf = tangent(Pb, C, R, +1)           # front tangent (blade side)
    a0 = np.arctan2(*(Tr - C)[::-1]); a1 = np.arctan2(*(Tf - C)[::-1])
    # arc goes from the back tangent over the top to the front tangent (clockwise when x points forward)
    if a1 > a0: a1 -= 2 * np.pi
    arc = C + R * np.c_[np.cos(np.linspace(a0, a1, n)), np.sin(np.linspace(a0, a1, n))]
    seg = lambda A, B, k: A + np.linspace(0, 1, k)[:, None] * (B - A)
    return np.vstack([seg(Pr, Tr, 40), arc, seg(Tf, Pb, 20), seg(Pb, Pt, 15)])


def span(p, R):
    """angle (rad) the contour wraps around the body circle; > 1.2 pi means a loop (not a tongue)."""
    cx, cy, rx, bx, by, tx, ty = p
    C = np.array([cx, cy])
    Tr = tangent(np.array([rx, ROOT_Y]), C, R, -1); Tf = tangent(np.array([bx, by]), C, R, +1)
    a0 = np.arctan2(*(Tr - C)[::-1]); a1 = np.arctan2(*(Tf - C)[::-1])
    if a1 > a0: a1 -= 2 * np.pi
    return a0 - a1


def dist(pts, poly):
    d = np.hypot(pts[:, None, 0] - poly[None, :, 0], pts[:, None, 1] - poly[None, :, 1])
    return d.min(1)


def frame_points(s):
    M = GA.masks(s)
    # origin as in g_anatomy (lowest back-wall pixel), to share coordinates
    acc = np.zeros(M[0].shape)
    for m in M: acc += GA.border(m, [1], [5])
    wall = acc > 0.2 * len(M); rr, cc = np.where(wall); back = cc > np.median(cc)
    k = np.argmax(rr * back); origin = (rr[k], cc[k])
    out = []
    for m in M:
        t = GA.border(m, [4], [5])
        P = GA.to_cm(np.c_[np.where(t)], origin)
        P = P[P[:, 1] > DATA_Y]
        # lower half: the root faces the back wall: keep only the rearmost point per pixel row (drops the
        # epiglottis / vallecula hook in front of it)
        if len(P):
            ymid = np.percentile(P[:, 1], 40)
            low = P[P[:, 1] < ymid]; keep = [P[P[:, 1] >= ymid]]
            for y in np.unique(low[:, 1]):
                r = low[low[:, 1] == y]; keep.append(r[np.argmin(r[:, 0])][None, :])
            P = np.vstack(keep)
        out.append(P)
    return out


def res_sym(P, p, R):
    """outline -> model distances, plus model -> outline for the blade / tip (35 front-most contour points), so the
    model cannot grow parts where there is no tongue."""
    c = contour(p, R)
    return np.r_[dist(P, c), 0.5 * dist(c[-35:], P)]


def fit_frame(P, R, x0):
    def res(p):
        return res_sym(P, p, R)
    lo = [-1, -1, -1.5, 2, -1, 2, -1]; hi = [10, 10, 4, 12, 9, 12, 9]
    best = None
    for x in ([x0] if x0 is not None else []) + inits(P, R):
        o = least_squares(res, np.clip(x, lo, hi), bounds=(lo, hi), loss='soft_l1', f_scale=0.15, max_nfev=150)
        e = float(np.sqrt(np.mean(dist(P, contour(o.x, R)) ** 2)))
        tot = float(np.sqrt(np.mean(res(o.x) ** 2)))
        if best is None or tot < best[2]: best = (o.x, e, tot)
    return best[0], best[1]


def circle_top(P):
    """algebraic circle fit (Kasa) to the upper half of the outline: a start for the body circle."""
    Q = P[P[:, 1] > np.median(P[:, 1])]
    A = np.c_[2 * Q[:, 0], 2 * Q[:, 1], np.ones(len(Q))]; b = (Q ** 2).sum(1)
    c = np.linalg.lstsq(A, b, rcond=None)[0]
    return c[0], c[1], np.sqrt(max(c[2] + c[0] ** 2 + c[1] ** 2, 0.1))


def inits(P, R):
    cx, cy, r = circle_top(P)
    top = P[np.argmax(P[:, 1])]
    k = np.argmax(P[:, 0]); tip = P[k]; rx = P[P[:, 1] < np.percentile(P[:, 1], 15), 0].mean()
    out = []
    for c in ((cx, cy), (top[0], top[1] - R), (0.5 * (P[:, 0].min() + P[:, 0].max()), top[1] - R)):
        out.append(np.array([c[0], c[1], rx, 0.5 * (c[0] + R + tip[0]), 0.5 * (c[1] + tip[1]) + 0.3, tip[0], tip[1]]))
    return out


def init(P):
    return inits(P, 2.5)[0]


def main():
    res = {}
    for s in range(1, 6):
        F = frame_points(s)
        # stage 1: R free per frame (on every 4th frame) -> person's R = median
        Rs = []
        for P in F[::4]:
            if len(P) < 20: continue
            def r2(q): return res_sym(P, q[:7], q[7])
            best = None
            for x0 in inits(P, 2.5):
                o = least_squares(r2, np.clip(np.r_[x0, 2.5], [-1, -1, -1.5, 2, -1, 2, -1, 1.2], [10, 10, 4, 12, 9, 12, 9, 4.5]), bounds=([-1, -1, -1.5, 2, -1, 2, -1, 1.2], [10, 10, 4, 12, 9, 12, 9, 4.5]), loss='soft_l1', f_scale=0.15, max_nfev=300)
                if best is None or o.cost < best.cost: best = o
            Rs.append(best.x[7])
        R = float(np.median(Rs))
        rms, pars = [], []; x0 = None
        for P in F:
            if len(P) < 20: rms.append(np.nan); pars.append(None); continue
            x, e = fit_frame(P, R, x0)
            x0 = x; rms.append(e); pars.append(x.round(3).tolist())
        rms = np.array(rms)
        ok = np.nanmean(rms <= 0.20)
        res['S%d' % s] = dict(R=round(R, 3), rms_med=round(float(np.nanmedian(rms)), 3),
                              rms_p90=round(float(np.nanpercentile(rms, 90)), 3), frac_ok=round(float(ok), 3),
                              params=pars, rms=[None if np.isnan(x) else round(float(x), 3) for x in rms])
        print('S%d R %.2f cm  rms median %.3f  p90 %.3f cm  frames <=0.20: %.0f %%' % (s, R, np.nanmedian(rms),
              np.nanpercentile(rms, 90), 100 * ok))
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'g_tongue_fit.json'), 'w'))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 5, figsize=(25, 9))
    for j, s in enumerate(range(1, 6)):
        F = frame_points(s); r = res['S%d' % s]
        idx = np.argsort(np.nan_to_num(np.array([x if x is not None else np.nan for x in r['rms']]), nan=-1))
        for row, k in ((0, idx[len(idx) // 2]), (1, idx[-1])):
            a = ax[row, j]; P = F[k]; a.plot(P[:, 0], P[:, 1], 'b.', ms=2)
            if r['params'][k] is not None:
                c = contour(np.array(r['params'][k]), r['R']); a.plot(c[:, 0], c[:, 1], 'r-')
            a.set_aspect('equal'); a.set_title('S%d frame %d rms %.2f cm (%s)' % (s, k + 1, r['rms'][k], 'median' if row == 0 else 'worst'))
    fig.tight_layout(); fig.savefig(os.path.join(HERE, '..', 'research', 'fig', 'g_tongue_fit.png'), dpi=60)


if __name__ == '__main__':
    main()
