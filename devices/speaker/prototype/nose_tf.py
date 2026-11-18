"""D8 (2026-11-18): the nasal murmur in the frequency domain. Measurement only.

Our network at one frame (the atlas a-m-a / a-n-a plan, mid-hold, and the mid-vowel), as v2 builds it, solved per
frequency: glottal volume velocity source -> pharynx (piriform fossae as closed side tubes) -> velum junction -> (oral
branch to the lips, with the lip radiation) || (port 0.5 cm -> nose cells with the sinuses as Helmholtz side branches ->
nostril radiation). Cells are lossy (viscous by their wetted perimeter, as v2) with yielding walls (v2's WALL_M/R/K).
Radiated pressure ~ jw (U_lips + U_nostrils). A second opinion on v2's geometry, independent of its time stepping.

    python3 nose_tf.py            # murmur re vowel bands, peaks and dips, for ours and the variants
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v2

RHO, C, MU = v2.RHO, v2.C, v2.MU
F = np.arange(50.0, 6000.0, 5.0); W = 2 * np.pi * F
B = ((60, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 5000))
MEN = np.array([-0.3, -19.8, -18.7, -13.2, -19.2])


def cell(A, l, per=None, wall=True):
    """ABCD of a lossy cell: series R (viscous, perimeter per) + jwL; shunt jwC + wall admittance (perimeter x l)"""
    A = max(A, 1e-4); per = 2 * np.sqrt(np.pi * A) if per is None else per
    Zs = per / A ** 2 * np.sqrt(W * RHO * MU / 2) + 1j * W * RHO / A
    Yp = 1j * W * A / (RHO * C ** 2)
    if wall:
        Yp = Yp + 1.0 / ((v2.WALL_R + 1j * W * v2.WALL_M + v2.WALL_K / (1j * W)) / per)
    g = np.sqrt(Zs * Yp); Zc = np.sqrt(Zs / Yp); ch, sh = np.cosh(g * l), np.sinh(g * l)
    M = np.empty((len(W), 2, 2), complex); M[:, 0, 0] = ch; M[:, 0, 1] = Zc * sh; M[:, 1, 0] = sh / Zc; M[:, 1, 1] = ch
    return M


def shunt(Y):
    M = np.zeros((len(W), 2, 2), complex); M[:, 0, 0] = 1; M[:, 1, 1] = 1; M[:, 1, 0] = Y; return M


def zrad(a):
    r = np.sqrt(max(a, 1e-4) / np.pi); ka = W / C * r
    Re = ka ** 2 / 2 / (1 + ka ** 2 / 2); Im = (8 * ka / (3 * np.pi)) / (1 + (8 * ka / (3 * np.pi)) ** 2)
    return RHO * C / max(a, 1e-4) * (Re + 1j * Im)


def mul(Ms):
    out = shunt(np.zeros(len(W)))
    for M in Ms: out = out @ M
    return out


def closed_tube_Y(A, L, n=4):
    """admittance looking into a tube closed at its far end (rigid)"""
    M = mul([cell(A, L / n) for _ in range(n)])
    return M[:, 1, 0] / M[:, 0, 0]          # [P;U]_in = M [P_end; 0] (rigid end) -> U/P = C / A


def helm_Y(a_n, l_n, V):
    """Helmholtz side branch: neck (inertance + viscous) then a rigid volume"""
    Z = 1j * W * RHO * l_n / a_n + 2 * np.sqrt(np.pi * a_n) / a_n ** 2 * np.sqrt(W * RHO * MU / 2) * l_n \
        + RHO * C ** 2 / (1j * W * V)
    return 1.0 / Z


def load_end(M, Zr):
    """input impedance and U_out / U_in of a two-port M ending in Zr"""
    A_, B_, C_, D_ = M[:, 0, 0], M[:, 0, 1], M[:, 1, 0], M[:, 1, 1]
    return (A_ * Zr + B_) / (C_ * Zr + D_), 1.0 / (C_ * Zr + D_)


def nose_default():
    K = v2.AIR_K
    prof = np.array([2.5, 2.8, 2.4, 1.8, 1.6, 1.8, 2.2, 2.4, 2.0, 1.6, 1.4])
    na, ndx = v2.resample(prof, 11.0 * K); na = na * K ** 2
    xp = np.linspace(0, 1, len(na)); per = (6.0 + 9.0 * np.sin(np.pi * np.clip((xp - 0.1) / 0.75, 0, 1))) * K
    sin = []
    for name, pos, a_n, l_n, f, ns in (('max', 0.55, 0.05, 0.5, 450.0, 2), ('fro', 0.75, 0.04, 1.0, 1000.0, 2),
                                         ('sph', 0.25, 0.06, 0.4, 1500.0, 1)):
        a_n, l_n, f = a_n * K ** 2, l_n * K, f / K
        V = a_n / l_n * (C / (2 * np.pi * f)) ** 2
        sin += [(int(pos * (len(na) - 1)), a_n, l_n, V)] * ns
    return dict(A=na, dx=ndx, per=per, sin=sin, nostril=na[-1])


def solve(areas, L, vp, nose, port_l=0.5, vp_frac=0.55, piri=True):
    """-> radiated |p| per unit glottal volume velocity (complex sum of lips and nostrils), and the parts"""
    n = len(areas); dx = L / n; iv = int(vp_frac * (n - 1))
    # oral branch: from the velum cell's downstream edge to the lips
    Mo = mul([cell(areas[c], dx) for c in range(iv + 1, n)])
    Zo, ro = load_end(Mo, zrad(areas[-1]))
    # nasal branch: port tube then nose cells (sinus shunts after their cell), nostril radiation
    els = [cell(vp, port_l, wall=False)] if vp > 0 else []
    for k, a in enumerate(nose['A']):
        els.append(cell(a, nose['dx'], per=nose['per'][k]))
        for (ks, a_n, l_n, V) in nose['sin']:
            if ks == k: els.append(shunt(helm_Y(a_n, l_n, V)))
    Mn = mul(els)
    Zn, rn = load_end(Mn, zrad(nose['nostril']))
    if vp <= 0: Zn = np.full(len(W), 1e12 + 0j); rn = np.zeros(len(W))
    Zv = 1.0 / (1.0 / Zo + 1.0 / Zn)
    # pharynx: glottis edge -> through the velum cell; piriform fossae at 2 cm
    ip = min(n - 1, int(round(2.0 / dx)))
    els = []
    for c in range(0, iv + 1):
        els.append(cell(areas[c], dx))
        if piri and c == ip:
            els += [shunt(2 * closed_tube_Y(0.74 * v2.AIR_K ** 2, 1.75 * v2.AIR_K))]
    Mp = mul(els)
    _, rv = load_end(Mp, Zv)                         # U at the velum per U glottis
    Pv = rv * Zv
    Uo = Pv / Zo * ro; Un = Pv / Zn * rn
    return np.abs(1j * W * (Uo + Un)), np.abs(1j * W * Uo), np.abs(1j * W * Un)


def bands(H):
    return np.array([10 * np.log10((H[(F >= lo) & (F < hi)] ** 2).mean()) for lo, hi in B])


def peaks(H, lo=100, hi=5000):
    d = 20 * np.log10(H); s = (F > lo) & (F < hi); i = np.where(s)[0]
    pk = [int(F[j]) for j in i[1:-1] if d[j] > d[j - 1] and d[j] > d[j + 1]]
    dp = [int(F[j]) for j in i[1:-1] if d[j] < d[j - 1] and d[j] < d[j + 1]]
    return pk, dp


def bw(H, f0):
    d = 20 * np.log10(H); j = int(np.argmin(np.abs(F - f0))); top = d[j]
    l = j
    while l > 0 and d[l] > top - 3: l -= 1
    r = j
    while r < len(F) - 1 and d[r] > top - 3: r += 1
    return int(F[r] - F[l])


def frames(c, v='aa'):
    """atlas aa-C-aa plan: (areas, L, vp) at the hold's middle and at the second vowel's middle"""
    import atlas as AT, score as SC, human_bench as HB
    seg = AT.vcv(v, c, 0.12)
    real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try:
        art = SC.build([], v2.CPS)
    finally:
        SC.timeline = real
    A = np.array(art['aopen'], float); Ls = np.asarray(art['lens']); vp = np.asarray(art['vp'])
    off = HB.LEAD - seg[0][0]
    tm = off + 0.5 * (seg[1][0] + seg[1][1]); tv = off + 0.5 * (seg[2][0] + seg[2][1])
    im, iw = int(tm * v2.CPS), int(tv * v2.CPS)
    return (np.maximum(A[im], v2.FLOOR), Ls[im], vp[im]), (np.maximum(A[iw], v2.FLOOR), Ls[iw], vp[iw])


def report(tag, H, Hv):
    b = bands(H) - bands(Hv); pk, dp = peaks(H)
    print('%-34s murmur re vowel %s | err %.1f dB | peaks %s | dips %s | B1 %d' %
          (tag, np.round(b, 1), np.abs(b - MEN).mean(), pk[:5], dp[:4], bw(H, pk[0]) if pk else -1))
    return b


if __name__ == '__main__' and len(sys.argv) == 1:
    nz = nose_default()
    for c in ('m', 'n'):
        (Am, Lm, vpm), (Av, Lv, vpv) = frames(c)
        print('%s: hold vp %.2f cm2, min area %.4f at cell %d/%d, L %.1f; vowel vp %.3f' % (c, vpm, Am.min(), Am.argmin(), len(Am), Lm, vpv))
        Hv = solve(Av, Lv, vpv, nz)[0]
        report(c + ' ours', solve(Am, Lm, vpm, nz)[0], Hv)


def frozen(areas, L, vp, f0=146.8, dur=0.8):
    """v2 sings one frozen frame -> (sound 44.1 kHz, glottal flow at FS) of the last 0.4 s"""
    import score as SC
    nf = int(dur * v2.CPS); A = np.repeat(areas[None, :], nf, 0)
    N = int(nf / v2.CPS * v2.FS); Pl = SC.breath(np.full(nf, f0), v2.CPS, N)
    y, ug, ag = v2.synth(A, np.full(nf, L), np.full(nf, vp), np.ones(nf), np.full(nf, f0), Pl, teeth=np.full(nf, 1.9), holds=[])
    y = np.asarray(y, float); ug = np.asarray(ug, float)
    return y[-int(0.4 * 44100):], ug[-int(0.4 * v2.FS):]


def tdbands(x, sr):
    from scipy.signal import welch
    f, P = welch(x, sr, nperseg=4096)
    return np.array([10 * np.log10(P[(f >= lo) & (f < hi)].mean()) for lo, hi in B]), f, P


def check_static():
    """the model against v2 itself, both frames frozen: murmur re vowel bands, and the transfer |P / Ug| per band"""
    nz = nose_default()
    for c in ('m',):
        (Am, Lm, vpm), (Av, Lv, vpv) = frames(c)
        ym, um = frozen(Am, Lm, vpm); yv, uv = frozen(Av, Lv, vpv)
        bm, f, Pm = tdbands(ym, 44100); bv, _, Pv = tdbands(yv, 44100)
        gm, fg, Gm = tdbands(um, v2.FS); gv, _, Gv = tdbands(uv, v2.FS)
        print('v2 frozen %s: murmur re vowel %s ; glottal flow murmur re vowel %s' % (c, np.round(bm - bv, 1), np.round(gm - gv, 1)))
        print('v2 transfer (sound - flow) murmur re vowel %s' % np.round((bm - gm) - (bv - gv), 1))
        Hm = solve(Am, Lm, vpm, nz)[0]; Hv = solve(Av, Lv, vpv, nz)[0]
        print('model transfer murmur re vowel     %s' % np.round(bands(Hm) - bands(Hv), 1))
        np.savez('/tmp/static_%s.npz' % c, f=f, Pm=Pm, Pv=Pv, fg=fg, Gm=Gm, Gv=Gv, Hm=Hm, Hv=Hv)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'static':
    check_static()


# ------------------------------------------------------------------ variants
# VTL (Birkholz; Tube.cpp): Dang & Honda (1994) subject 1, 19 sections x 0.6 cm (11.4 cm), port end first
VTL_A = np.array([1.63, 2.07, 2.72, 3.59, 4.24, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, 0.76, 1.41, 1.74, 1.30, 1.74, 0.76])
VTL_SIN = [(8, 0.185, 0.3, 11.3), (9, 0.185, 0.3, 6.8), (11, 0.145, 0.45, 33.0), (12, 0.11, 1.0, 6.2)]   # (section, neck A, l, V)


def nose_vtl(per='circle', sin=True):
    n = len(VTL_A); x = (np.arange(n) + 0.5) * 0.6
    if per == 'circle':
        P = 2 * np.sqrt(np.pi * VTL_A)
    else:   # Dang, Honda & Suzuki 1994 (TR-H-0030) mean circumferences: posterior 5.8, middle 20.2, anterior 8.6 cm
        P = np.where(x < 3.9, 5.8, np.where(x < 3.9 + 4.4, 20.2, 8.6))
    return dict(A=VTL_A.copy(), dx=0.6, per=P, sin=VTL_SIN if sin else [], nostril=VTL_A[-1])


# men's murmur re the following vowel (NUS, six atlas men; d8 split): aa n 18, iy n 120
TGT = dict(aa=np.array([2.1, -23.8, -23.2, -10.6, -20.0]), iy=np.array([-1.2, -9.9, -2.8, -17.0, -21.5]))


def variants(v='aa', wallr=None):
    if wallr: v2.WALL_R = wallr
    T_AA = TGT[v]
    (Am, Lm, vpm), (Av, Lv, vpv) = frames('m', v)
    Hv = solve(Av, Lv, vpv, nose_default())[0]
    def go(tag, nz, vp=vpm):
        H = solve(Am, Lm, vp, nz)[0]; b = bands(H) - bands(Hv); pk, dp = peaks(H)
        print('%-40s %s | err %.1f dB | peaks %s | dips %s | B1 %d' %
              (tag, np.round(b, 1), np.abs(b - T_AA).mean(), pk[:5], dp[:4], bw(H, pk[0]) if pk else -1))
        return np.abs(b - T_AA).mean()
    print('%-40s %s   (wall R %d)' % ('men, before ' + v, T_AA, v2.WALL_R))
    nd = nose_default()
    go('ours', nd)
    for k in (2.5, 5.0):
        z = dict(nd); z['per'] = nd['per'] * k; go('ours, loss x%.1f' % k, z)
    z = dict(nd); z['sin'] = []; go('ours, no sinuses', z)
    z = dict(nd); z['nostril'] = 0.76; go('ours, nostril 0.76', z)
    for vp in (0.2, 0.5, 2.0): go('ours, port %.1f' % vp, nd, vp)
    go('VTL nose (Dang s1), circle perim', nose_vtl())
    go('VTL nose, Dang circumferences', nose_vtl('dang'))
    go('VTL nose, Dang circ, no sinuses', nose_vtl('dang', False))
    for vp in (0.2, 0.5): go('VTL nose, Dang circ, port %.1f' % vp, nose_vtl('dang'), vp)
    z = dict(nd); z['sin'] = [(int(round(k * 0.6 / nd['dx'])), a, l, V) for k, a, l, V in VTL_SIN]; go('ours + VTL sinuses', z)
    z = nose_vtl('dang'); z['sin'] = [(int(round(k * nd['dx'] / 0.6)), a, l, V) for k, a, l, V in nd['sin']]; go('VTL nose + our sinuses', z)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'var':
    variants(*(sys.argv[2:3] or ['aa']), wallr=float(sys.argv[3]) if len(sys.argv) > 3 else None)


# the murmur's own shape (bands re its 60-500 Hz band): independent of the following vowel. Men: the median over the
# contexts (d8 split, NUS; before aa [0 -23.0 -28.6 -30.9 -47.0], before iy [0 -23.4 -32.3 -34.7 -48.9])
SHAPE_MEN = np.array([0.0, -23.2, -30.5, -32.8, -48.0])


def shapes(c='m'):
    """murmur shape = |H_model| x |Ug of v2's frozen murmur| per band, re its lows; ours (v2 frozen) for reference"""
    from scipy.signal import welch
    (Am, Lm, vpm), _ = frames(c)
    y, ug = frozen(Am, Lm, vpm)
    bo, _, _ = tdbands(y, 44100)
    fg, G = welch(ug, v2.FS, nperseg=8192); Gi = np.interp(F, fg, G)
    def sh(nz, vp=vpm):
        H = solve(Am, Lm, vp, nz)[0]; P = H ** 2 * Gi
        b = np.array([10 * np.log10(P[(F >= lo) & (F < hi)].mean()) for lo, hi in B]); return b - b[0]
    print('%-34s %s' % ('men murmur shape', SHAPE_MEN))
    print('%-34s %s | err %.1f' % ('v2 frozen (ours)', np.round(bo - bo[0], 1), np.abs(bo - bo[0] - SHAPE_MEN).mean()))
    nd = nose_default()
    for tag, nz, vp in (('model: ours', nd, vpm), ('model: ours, port 0.5', nd, 0.5),
                        ('model: VTL nose, Dang circ', nose_vtl('dang'), vpm), ('model: VTL nose, Dang circ, port 0.5', nose_vtl('dang'), 0.5),
                        ('model: VTL nose, circle', nose_vtl(), vpm)):
        s = sh(nz, vp); print('%-34s %s | err %.1f' % (tag, np.round(s, 1), np.abs(s - SHAPE_MEN).mean()))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'shape':
    shapes(*(sys.argv[2:3] or ['m']))
