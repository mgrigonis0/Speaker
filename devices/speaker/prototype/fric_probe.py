"""C3 step 0 (runs/c3; design runs/st3b): the FILTER the fricative source sees, apart from the source.

The plan's area function at the middle of each fricative (aa-C-aa, as the atlas builds it) is frozen. A flat series
pressure source is put at a point x (cm behind the lip opening). The radiated pressure (jw U_lips) is computed in the
frequency domain: a chain of lossy uniform cells (Flanagan's viscous series resistance, S / A^2 sqrt(w rho mu / 2), S the
circular perimeter), a rigid glottal end, a baffled-piston radiation load. Independent of v2's time-domain network (a
second opinion on the same geometry).
Validation: the ideal tube (no loss, open end p = 0) must put its first peak at c / 4L within 1 %.

    python3 fric_probe.py check
    python3 fric_probe.py run            # s sh f th z v: bands and centroid at the old and the new source points
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB

RHO, C, MU = 1.14e-3, 35000.0, 1.86e-4
F = np.linspace(100.0, 20000.0, 1991)
BANDS = ((1000, 4000), (4000, 8000), (8000, 12000), (12000, 20000))


def chain(A, dx, f, loss=True):
    """per-cell ABCD matrices (lips last) at frequencies f -> array (ncell, nf, 2, 2)"""
    w = 2 * np.pi * f
    out = []
    for a in A:
        a = max(a, 1e-4)
        Z0 = RHO * C / a
        if loss:
            S = 2 * np.sqrt(np.pi * a)
            R = S / a ** 2 * np.sqrt(w * RHO * MU / 2)          # series resistance per cm
            Lm = RHO / a; Cm = a / (RHO * C ** 2)
            Zs = R + 1j * w * Lm; Yp = 1j * w * Cm
            g = np.sqrt(Zs * Yp); Zc = np.sqrt(Zs / Yp)
        else:
            g = 1j * w / C; Zc = Z0 * np.ones_like(w)
        ch, sh = np.cosh(g * dx), np.sinh(g * dx)
        M = np.empty((len(f), 2, 2), complex)
        M[:, 0, 0] = ch; M[:, 0, 1] = Zc * sh; M[:, 1, 0] = sh / Zc; M[:, 1, 1] = ch
        out.append(M)
    return np.array(out)


def zrad(a, f, ideal=False):
    if ideal:
        return np.zeros_like(f, complex)
    r = np.sqrt(a / np.pi); ka = 2 * np.pi * f / C * r
    Re = ka ** 2 / 2 / (1 + ka ** 2 / 2); Im = (8 * ka / (3 * np.pi)) / (1 + (8 * ka / (3 * np.pi)) ** 2)
    return RHO * C / a * (Re + 1j * Im)


def transfer(A, L, xsrc, f=F, ideal=False):
    """radiated |p| for a unit series pressure source xsrc cm behind the lip opening (on the nearest cell edge)"""
    n = len(A); dx = L / n
    M = chain(A, dx, f, loss=not ideal)
    k = int(round(n - xsrc / dx)); k = min(max(k, 1), n - 1)       # edge between cell k-1 and k
    # forward: from the lips back to edge k, with U_lips = 1
    Zr = zrad(A[-1], f, ideal)
    v = np.stack([Zr, np.ones_like(f, complex)], 1)[:, :, None]     # [P, U] at the lips
    for c in range(n - 1, k - 1, -1):
        v = M[c] @ v
    Pf, Uf = v[:, 0, 0], v[:, 1, 0]                                    # at edge k, downstream side, per U_lips = 1
    Zf = Pf / Uf
    # backward: rigid glottal end (U = 0), from cell 0 up to edge k
    vb = np.stack([np.ones_like(f, complex), np.zeros_like(f, complex)], 1)[:, :, None]
    for c in range(0, k):
        Mi = np.linalg.inv(M[c]); vb = Mi @ vb                          # [P, U] at the cell's downstream edge
    Zb = -vb[:, 0, 0] / vb[:, 1, 0]                                    # impedance looking back (U positive downstream)
    U_src = 1.0 / (Zb + Zf)
    U_lip = U_src / Uf
    return np.abs(1j * 2 * np.pi * f * U_lip)


def bands(H, f=F):
    P = H ** 2
    tot = [10 * np.log10(P[(f >= lo) & (f < hi)].mean()) for lo, hi in BANDS]
    sel = (f >= 1000) & (f < 10000)
    return np.array(tot), float((f[sel] * P[sel]).sum() / P[sel].sum()), float(f[(f >= 1000)][np.argmax(P[f >= 1000])])


def check():
    L = 17.5; A = np.full(44, 3.0)
    H = transfer(A, L, 8.0, ideal=True)
    pk = F[np.argmax(H[F < 1000])]
    print('ideal 17.5 cm tube: first peak %.0f Hz, c/4L %.0f Hz (%.1f %%)' % (pk, C / (4 * L), 100 * (pk / (C / (4 * L)) - 1)))
    return abs(pk / (C / (4 * L)) - 1) < 0.01


def shapes(phones=('s', 'sh', 'f', 'th', 'z', 'v')):
    """the plan's mid-consonant area function (aa-C-aa as the atlas builds it): A (glottis -> lips), L, teeth (cm)"""
    import atlas as AT, score as SC, v2
    refs = AT.load_refs(); out = {}
    for p in phones:
        seg = AT.vcv('aa', p, refs[p]['dur'])
        real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
        try:
            art = SC.build([], v2.CPS)
        finally:
            SC.timeline = real
        i = int((HB.LEAD + AT.VDUR + 0.5 * refs[p]['dur']) * v2.CPS)
        A = np.maximum(np.asarray(art['aopen'][i], float), 1e-4)
        out[p] = dict(A=A.tolist(), L=float(art['lens'][i]), teeth=float(art['teeth'][i]))
    return out


def run():
    assert check()
    S = shapes(); men = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'cx1', 'men_bands.json')))
    res = {}
    for p, s in S.items():
        A = np.array(s['A']); L = s['L']; n = len(A); dx = L / n
        k = 4 + int(np.argmin(A[4:])); amin = A[k]
        # the constriction (Birkholz): contiguous cells with A < amin + 0.2, its downstream end = the exit
        e = k
        while e + 1 < n and A[e + 1] < amin + 0.2: e += 1
        x_exit = (n - (e + 1)) * dx                                    # cm behind the lip opening
        D = x_exit - s['teeth']
        old_dip = s['teeth']; old_q = (n - (k + 1)) * dx
        new = s['teeth'] if 0 < D <= 2.0 else (max(x_exit - 0.25, 0.0) if D > 2.0 else max(x_exit - 0.15, 0.0))
        row = dict(amin=round(float(amin), 3), x_exit=round(x_exit, 2), teeth=round(s['teeth'], 2), D=round(D, 2),
                   lips=round(float(A[-1]), 2), front_len=round(x_exit, 2))
        for nm, x in (('teeth', old_dip), ('exit', old_q), ('rule', new)):
            b, cen, pk = bands(transfer(A, L, x))
            row[nm] = dict(x=round(x, 2), shape=np.round(b - b.max(), 1).tolist(), cen=round(cen), peak=round(pk))
        if p in men:
            mb = np.array(men[p]['bands']); row['men'] = dict(shape=np.round(mb - mb.max(), 1).tolist(), cen=round(men[p]['cen']))
        res[p] = row
        print(p, json.dumps(row))
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'c3'), exist_ok=True)
    json.dump(dict(res=res, shapes=S), open(os.path.join(HERE, '..', 'research', 'runs', 'c3', 'filter_probe.json'), 'w'), indent=1)


if __name__ == '__main__':
    {'check': check, 'run': run}[sys.argv[1]]()
