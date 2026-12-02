"""The small TRACT accent for the device (2026-12-02, mockup 03): the model's own midsagittal organs (the MRI back wall
and palate, the tongue contour, lips, incisor, larynx) extruded into thin slabs and seen turned toward the user and
tilted down, flat-shaded in the theme's greys with the accent on the tongue only. Pure geometry -> SVG paths, so the
same code can later move to the device's C++ painter (polygons + flat fills).

    svg = tract3d.draw(frame, cx, cy, size, accent_rgb, S)     frame: outer / inner / incisor / lip_h (tract_frames_01.json)
"""
import math

YAW, PITCH = math.radians(30), math.radians(-4)    # turned toward the viewer, nearly level (user 05:53: "B 30/-4")
PERSP = 60.0                                         # camera distance, cm: a mild perspective
LIGHT = (0.55, 0.65, 0.55)                          # from the upper right, in front: the face catches it


def _norm(v):
    n = math.sqrt(sum(a * a for a in v)) or 1.0
    return tuple(a / n for a in v)


L = _norm(LIGHT)


def _rot(p):
    x, y, z = p
    # yaw about the vertical axis: the face (+x) turns toward the viewer (+z)
    x, z = x * math.cos(YAW) - z * math.sin(YAW), x * math.sin(YAW) + z * math.cos(YAW)
    # pitch about the horizontal axis: look down
    y, z = y * math.cos(PITCH) - z * math.sin(PITCH), y * math.sin(PITCH) + z * math.cos(PITCH)
    if PERSP > 0:                                    # a mild perspective: the far side shrinks a little
        k = PERSP / (PERSP - z)
        x, y = x * k, y * k
    return x, y, z


def _shade(base, k):
    return tuple(max(0, min(255, int(c * k))) for c in base)


def _hx(c, a=1.0):
    return "rgba(%d,%d,%d,%.3f)" % (c[0], c[1], c[2], a)


def _smooth(poly, k):
    """moving average (display only: the MRI wall's pixel steps read as damage at this size)"""
    out = []
    for i in range(len(poly)):
        w = poly[max(0, i - k):i + k + 1]
        out.append((sum(p[0] for p in w) / len(w), sum(p[1] for p in w) / len(w)))
    out[0] = poly[0]
    return out


def _catmull(poly, n=6, closed=False):
    """a Catmull-Rom curve through the points (n per span): soft organic outlines instead of straight segments"""
    P = list(poly); m = len(P); out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1, p2 = P[i], P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(tuple(P[-1]))
    return out


def _curve(a, c, b, n=10):
    """quadratic Bezier a -> b through control c"""
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in [k / n for k in range(1, n)]]


def _slab(poly, z0, z1, closed=True):
    """side quads and the front cap of a polygon extruded from z0 (back) to z1 (front)"""
    quads = []
    n = len(poly)
    for i in range(n if closed else n - 1):
        a, b = poly[i], poly[(i + 1) % n]
        quads.append([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)])
    cap = [(x, y, z1) for x, y in poly]
    return quads, cap


def _bevel(poly, z0, z1, inset=0.25, bz=0.35):
    """a slab whose front edge is rounded: sides from z0 to z1 - bz, a sloped ring to the front face inset by `inset`"""
    cxp = sum(p[0] for p in poly) / len(poly); cyp = sum(p[1] for p in poly) / len(poly)
    inner = []
    for i, (x, y) in enumerate(poly):                  # inset along the local normal (toward the inside)
        a = poly[i - 1]; b = poly[(i + 1) % len(poly)]
        tx, ty = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        if (cxp - x) * nx + (cyp - y) * ny < 0:
            nx, ny = -nx, -ny
        inner.append((x + nx * inset, y + ny * inset))
    quads, _ = _slab(poly, z0, z1 - bz)
    ring = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; ai, bi = inner[i], inner[(i + 1) % len(poly)]
        ring.append([(a[0], a[1], z1 - bz), (b[0], b[1], z1 - bz), (bi[0], bi[1], z1), (ai[0], ai[1], z1)])
    cap = [(x, y, z1) for x, y in inner]
    return quads + ring, cap


def _normal(q):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = q[0], q[1], q[2]
    u = (bx - ax, by - ay, bz - az); v = (cx - ax, cy - ay, cz - az)
    return _norm((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]))


def _rot2(p, c, deg):
    """rotate a 2-D point about c by deg (counter-clockwise)"""
    a = math.radians(deg); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


STATE0 = dict(larynx=0.0, jaw=0.0, tongue=0.0, breath=0.5, folds=0.0, voice=0.0)


def pick_frame(fr, frames):
    """the MRI frame whose tongue is nearest the model's (its airway-side points to the model's contour above y 2)"""
    import numpy as np
    m = np.array([p for p in fr["inner"] if p[1] > 2.0])
    best, bi = 1e9, 0
    for i, f in enumerate(frames):
        t = np.array([p for p, a in zip(f["tongue"], f["tongue_air"]) if a and p[1] > 2.0])
        if len(t) == 0:
            continue
        dd = np.sqrt(((m[:, None, :] - t[None, :, :]) ** 2).sum(-1)).min(1).mean()
        if dd < best:
            best, bi = dd, i
    return bi


def _arc_above(c, ycut):
    """the part of a closed outline above ycut that holds its top, from its back crossing to its front crossing"""
    n = len(c)
    above = [p[1] > ycut for p in c]
    top = max(range(n), key=lambda i: c[i][1])
    i0 = top
    while above[(i0 - 1) % n]:
        i0 = (i0 - 1) % n
    i1 = top
    while above[(i1 + 1) % n]:
        i1 = (i1 + 1) % n
    arc = [c[(i0 + k) % n] for k in range((i1 - i0) % n + 1)]
    return arc if arc[0][0] < arc[-1][0] else arc[::-1]                 # back -> over the top -> front


def _lower_run(c, air):
    """the longest run of outline points not facing the airway (the tongue's underside and front against the jaw)"""
    n = len(c); best, bs, cur, cs = 0, 0, 0, 0
    for k in range(2 * n):
        if not air[k % n]:
            if cur == 0:
                cs = k
            cur += 1
            if cur > best and cur <= n:
                best, bs = cur, cs
        else:
            cur = 0
    return [c[(bs + k) % n] for k in range(best)]


def draw(fr, cx, cy, size, acc, S, grey=(190, 189, 192), dark=(70, 70, 74), panel=(31, 31, 32), state=None, mri=None):
    """-> an SVG fragment: the organs fitted into a size x size box centred at (cx, cy) (device px).
    state (the knobs, display only): larynx cm (+ lower), jaw deg (+ open), tongue cm (+ back = hard), breath 0..1,
    folds -1 (breathy, open) .. +1 (pressed), voice -1 (deep) .. +1 (high)."""
    st = dict(STATE0); st.update(state or {})
    outer, inner, inc, lh = fr["outer"], fr["inner"], fr["incisor"], fr["lip_h"]
    bottom = -2.4
    D = 1.6                                            # slab half-depth, cm (a display choice, not anatomy)
    TMJ = (2.6, 5.6)                                   # the jaw's hinge, in front of the ear (display)
    jaw = st["jaw"]
    ldrop = st["larynx"]
    # voice: a deeper voice = a longer, larger throat: the larynx sits lower (display: 0.8 cm per unit)
    ldrop += -0.8 * st["voice"]
    parts = []                                         # (polygon in 3D, colour, alpha)
    head = []                                          # drawn first: the head the organs sit in
    # the head in profile, cm, in the model's frame (incisor ~ (8.5, 4.9), palate top ~7.5, larynx ~ -2.4): proportions
    # from adult male head anthropometry, a display shape only (the model has no skin, skull or spine). The neck runs
    # straight on below the fade (it continues into a body: user 05:56).
    prof = [(4.7, -12.5), (4.7, -9.0), (4.9, -4.2), (5.7, -2.6), (5.6, -1.6), (6.4, -0.9), (8.4, -0.4), (9.9, 0.2),
            (10.4, 1.3), (10.2, 2.3), (9.9, 2.7), (10.5, 3.5), (10.4, 4.3), (10.0, 4.7), (10.6, 5.2), (10.6, 6.2),
            (10.3, 6.8), (11.2, 7.0), (12.3, 7.7), (12.2, 8.3), (11.2, 9.8), (10.4, 11.1), (10.9, 12.2), (10.8, 13.6),
            (10.4, 15.2), (9.2, 17.1), (6.0, 19.0), (1.0, 19.7), (-4.0, 18.6), (-7.4, 15.6), (-8.6, 11.5), (-8.2, 7.6),
            (-6.4, 4.6), (-5.2, 2.0), (-5.0, -9.0), (-5.0, -12.5)]
    # the chin and lower lip ride on the jaw: profile points below the mouth turn about the hinge
    prof = [(_rot2(p, TMJ, -jaw) if (p[1] < 4.7 and p[0] > 5.5) else p) for p in prof]
    prof = _catmull(prof, 5, closed=True)
    q, cap = _slab(prof, -3.4, 0.0)
    head += [(qq, (78, 77, 82), 1.0) for qq in q] + [(cap, (46, 46, 49), 1.0)]
    # the neck vertebrae behind the throat
    for k in range(4):
        yb = -7.4 + k * 2.2
        vb = _catmull([(-3.0, yb + 0.1), (-1.5, yb + 0.15), (-1.35, yb + 0.8), (-1.5, yb + 1.45), (-3.0, yb + 1.5), (-3.15, yb + 0.8)], 3, closed=True)
        q, cap = _slab(vb, -1.2, 0.0)
        parts += [(qq, (88, 87, 92), 1.0) for qq in q] + [(cap, (92, 91, 96), 1.0)]
    # the jaw bone (mandible): the chin at the front, the body under the tongue's floor, back to its angle; it turns
    # about the hinge with the jaw knob and carries the lower teeth, the lower lip, the tongue's floor
    mand = [(9.7, 0.5), (10.0, 1.6), (9.6, 2.9), (9.0, 3.3), (8.7, 2.2), (7.0, 1.1), (4.6, 1.2), (3.3, 1.9), (2.9, 3.2),
            (2.3, 3.0), (2.4, 0.9), (3.4, -0.1), (6.4, -0.3), (8.8, -0.2)]
    mand = [(x, y - 1.1) if x < 8.6 else (x, y - 0.5 * max(0.0, 2.2 - y) / 2.2) for x, y in mand]   # under the tongue's floor
    mand = [_rot2(p, TMJ, -jaw) for p in mand]
    q, cap = _slab(_catmull(mand, 3, closed=True), -3.0, -1.9)          # the body of the mandible is lateral: behind
    parts += [(qq, (110, 109, 114), 1.0) for qq in q] + [(cap, (120, 119, 124), 1.0)]
    chin = [_rot2(p, TMJ, -jaw) for p in [(8.6, -0.5), (9.4, -0.3), (9.6, 0.9), (9.3, 2.1), (8.9, 2.3), (8.6, 1.0)]]
    q, cap = _slab(_catmull(chin, 3, closed=True), -1.4, -0.3)          # the chin (symphysis) on the midline
    parts += [(qq, (138, 137, 142), 1.0) for qq in q] + [(cap, (150, 149, 153), 1.0)]
    ly = inc[1] - 0.35 - lh
    lt = [(inc[0] - 0.35, ly), (inc[0] - 0.05, ly), (inc[0] + 0.05, ly - 0.85), (inc[0] - 0.3, ly - 0.85)]
    lt = [_rot2(p, TMJ, -jaw) for p in lt]
    q, cap = _slab(lt, -D * 0.7, 0.0)
    parts += [(qq, (235, 234, 236), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]
    # the palate / back wall as a thin shell 0.5 cm thick above / behind the outer wall; its lowest part (below the
    # epiglottis) follows the larynx
    shell = _smooth([tuple(p) for p in outer], 4)
    shell = [(x, y - ldrop * max(0.0, min(1.0, (1.0 - y) / 3.0))) for x, y in shell]
    off = []
    for i, (x, y) in enumerate(shell):                 # offset outward (up / back) by 0.5 cm along the local normal
        a = shell[max(0, i - 1)]; b = shell[min(len(shell) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, ty) or 1
        off.append((x - ty / n * 0.5, y + tx / n * 0.5))
    wall = shell + off[::-1]
    q, cap = _slab(wall, -D, 0.0)
    i_shell = len(parts)
    parts += [(qq, grey, 1.0) for qq in q] + [(cap, grey, 1.0)]
    j_shell = len(parts)
    # the tongue (a muscle: muted flesh, not the accent). Its upper and back surface is the model's own contour (it
    # shapes the airway and the sound); the front, the tip and the underside are drawn as a real tongue's (user 06:08:
    # the model's circle-and-tangent tip reads as a wall): the dorsum curves down to a tip resting behind the lower
    # incisors, the underside runs back along the floor of the mouth and fans down to the hyoid. Rounded edges.
    con = [tuple(p) for p in inner if p[1] > bottom + 0.6]          # the contour, tip -> root
    con = [(x - st["tongue"] * max(0.0, min(1.0, (y - 1.0) / 3.0)), y) for x, y in con]
    con = _smooth(con, 5)
    ytop = max(p[1] for p in con)
    k = next(i for i, p in enumerate(con) if p[1] >= ytop - 0.35)    # where the dorsum begins (skip the blade)
    dors = con[k:]
    dors = [p for p in dors if p[1] > -1.4]                           # down to the hyoid's level
    root = dors[-1]
    ly0 = inc[1] - 0.35 - lh                                          # the lower incisors' edge (jaw closed)
    tipp = (inc[0] - 0.75, ly0 - 0.25)                                # the tip behind them
    d0 = dors[0]
    front = _curve(tipp, (d0[0] + 0.55, d0[1] - 0.15), d0, 12)        # the front of the dorsum, convex, down to the tip
    # under the tip: a thin tip (~0.5 cm), a hollow under it (the space under the tongue), then the lower muscle
    # (genioglossus) fanning forward and down to the inside of the chin, and the floor back to the hyoid
    under = [(tipp[0] - 0.45, tipp[1] - 0.32), (tipp[0] - 0.75, tipp[1] - 0.55)] \
        + _curve((tipp[0] - 0.75, tipp[1] - 0.55), (tipp[0] - 0.75, tipp[1] - 1.4), (7.9, 0.5), 8)
    floor = _curve((7.9, 0.5), (6.8, -0.9), (4.0, -1.5), 10) + [(4.0, -1.5)] \
        + _curve((4.0, -1.5), (root[0] + 0.7, -1.9), root, 8)
    body = [tipp] + front + dors + floor[::-1] + [(7.9, 0.5)] + under[::-1]
    body = [_rot2(p, TMJ, -jaw * 0.6) for p in body]
    flesh = (190, 128, 120)
    q, cap = _bevel(_smooth(body, 2), -D, 0.0, inset=0.28, bz=0.4)
    parts += [(qq, flesh, 1.0) for qq in q] + [(cap, flesh, 1.0)]
    sheen = [_rot2((x - 0.15 * 0, y - 0.45), TMJ, -jaw * 0.6) for x, y in (front[len(front) // 2:] + dors[: len(dors) // 2])]
    # the larynx: the thyroid cartilage in front of the airway's bottom, the folds across it (accent); it rides on the
    # larynx knob
    gx = (shell[-1][0] + inner[-1][0]) / 2
    gy = bottom + 0.4 - ldrop
    i_lar = len(parts)
    thy = [(gx + 0.6, gy + 1.0), (gx + 1.8, gy + 0.8), (gx + 2.0, gy - 0.2), (gx + 1.6, gy - 1.2), (gx + 0.7, gy - 1.3),
           (gx + 0.45, gy - 0.2)]
    q, cap = _slab(_catmull(thy, 3, closed=True), -D * 0.9, -0.1)
    parts += [(qq, (150, 149, 153), 1.0) for qq in q] + [(cap, (168, 167, 171), 1.0)]
    ring = [(gx + 0.55 * math.cos(a), gy - 1.1 + 0.3 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
    q, cap = _slab(ring, -D * 0.8, 0.0)                                # the cricoid ring below
    parts += [(qq, (120, 119, 123), 1.0) for qq in q] + [(cap, (135, 134, 138), 1.0)]
    j_lar = len(parts)
    # the lips (the lower one rides on the jaw) and the upper incisor
    for sgn in (1, -1):
        yc = inc[1] - 0.2 + sgn * (lh / 2 + 0.3)
        lip = [(inc[0] + 0.35 + 0.65 * math.cos(a) + 0.65, yc + 0.34 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
        if sgn < 0:
            lip = [_rot2(p, TMJ, -jaw) for p in lip]
        q, cap = _slab(lip, -D * 0.8, 0.0)
        parts += [(qq, grey, 1.0) for qq in q] + [(cap, grey, 1.0)]
    tooth = [(inc[0] - 0.18, inc[1] + 0.9), (inc[0] + 0.18, inc[1] + 0.9), (inc[0] + 0.12, inc[1]), (inc[0] - 0.12, inc[1])]
    q, cap = _slab(tooth, -D * 0.7, 0.0)
    parts += [(qq, (235, 234, 236), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]

    if mri is not None:
        # the real anatomy (Ruthven et al. 2023, subject 4: the speaker the model's walls come from): the head, the jaw
        # with the lower lip and the floor of the mouth, the soft palate, the teeth; the tongue's upper surface is the
        # model's, its underside the scan's (user 06:08). The scan ends just under the chin: the neck runs on into the fade.
        rj = lambda p: _rot2(p, TMJ, -jaw)
        # the scan's head outline above the level where its labels stop at the back (y ~ 0); below it the neck: its back
        # straight down from the back of the head, its front from under the chin past the larynx (front of the neck at
        # ~5 cm, adult male), into the fade
        arc = _arc_above([tuple(p) for p in mri["head"]], 1.2)
        back, front = arc[0], arc[-1]
        hd = [(rj(p) if (p[1] < 4.7 and p[0] > 5.5) else p) for p in arc] + [(5.6, -1.2), (5.0, -3.5), (4.9, -12.5),
                                                                              (-6.0, -12.5), (-6.2, -3.5), (back[0] + 1.6, -0.8)]
        head = []
        q, cap = _slab(_smooth(hd, 2), -3.4, 0.0)
        head += [(qq, (78, 77, 82), 1.0) for qq in q] + [(cap, (46, 46, 49), 1.0)]
        keep = parts[i_shell:j_shell] + parts[i_lar:j_lar]            # the wall shell and the larynx built above
        parts = []
        jw = [rj(tuple(p)) for p in mri["jaw"] if p[1] > 0.1]          # the scan's cut edge under the chin dropped
        q, cap = _bevel(_smooth(jw, 2), -2.2, -0.05, inset=0.18, bz=0.25)
        parts += [(qq, (92, 88, 92), 1.0) for qq in q] + [(cap, (100, 94, 98), 1.0)]
        if mri.get("velum"):
            q, cap = _bevel(_smooth([tuple(p) for p in mri["velum"]], 2), -1.6, 0.0, inset=0.12, bz=0.2)
            parts += [(qq, (170, 116, 112), 1.0) for qq in q] + [(cap, (176, 120, 116), 1.0)]
        if mri.get("teeth"):
            q, cap = _slab([tuple(p) for p in mri["teeth"]], -1.2, 0.0)
            parts += [(qq, (225, 224, 226), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]
        # the tongue: the model's contour (tip -> root, above the scan's lowest tongue point), then the scan's underside
        tl = [tuple(p) for p in mri["tongue"]]
        ybot = min(p[1] for p in tl) + 0.15
        mc = [(x - st["tongue"] * max(0.0, min(1.0, (y - 1.0) / 3.0)), y) for x, y in inner if y > ybot]
        mc = _smooth(mc, 4)
        low = _lower_run(tl, mri["tongue_air"])
        if low:
            # orient the underside from the root (near the model's root) to the front (near the model's tip)
            d0 = (low[0][0] - mc[-1][0]) ** 2 + (low[0][1] - mc[-1][1]) ** 2
            d1 = (low[-1][0] - mc[-1][0]) ** 2 + (low[-1][1] - mc[-1][1]) ** 2
            low = low if d0 <= d1 else low[::-1]
        tb = [_rot2(p, TMJ, -jaw * 0.6) for p in mc + low]
        q, cap = _bevel(_smooth(tb, 3), -D, 0.0, inset=0.25, bz=0.35)
        parts += [(qq, (190, 128, 120), 1.0) for qq in q] + [(cap, (190, 128, 120), 1.0)]
        parts += keep
        sheen = [_rot2((x, y - 0.4), TMJ, -jaw * 0.6) for x, y in mc if y > 2.5][::3]
    # project: fit the rotated head into the box (the neck below the fade is not counted)
    pts = [_rot(p) for poly, _, _ in head + parts for p in poly if p[1] > -9.3]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    sc = size / max(max(xs) - min(xs), max(ys) - min(ys))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    proj = lambda p: (cx + (p[0] - mx) * sc, cy - (p[1] - my) * sc)
    # the airway's centre line (for the breath): midway between the wall and the tongue, larynx -> lips
    tng = [_rot2(p, TMJ, -jaw * 0.6) for p in con]
    cl = []
    for x, y in shell[::-1]:
        if y < gy + 0.3:
            continue
        j = min(tng, key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2)
        cl.append(((x + j[0]) / 2, (y + j[1]) / 2))
    cl = [(gx, gy + 0.2)] + _smooth(cl, 3) + [(inc[0] + 1.6, inc[1] - 0.2)]
    glow = dict(sheen=[proj(_rot((x, y, 0.0))) for x, y in sheen], line=[proj(_rot((x, y, -0.4))) for x, y in cl], breath=st["breath"], folds=st["folds"],
                larynx=proj(_rot((gx, gy, -0.4))))

    faces = []
    for layer, group in ((0, head), (1, parts)):
      obj, members = 0, []
      for poly, col, al in group:
        r = [_rot(p) for p in poly]
        nrm = _normal(r) if len(r) >= 3 else (0, 0, 1)
        if nrm[2] < 0:
            nrm = tuple(-a for a in nrm)               # winding varies: face the viewer
        is_cap = len(poly) > 4
        depth = sum(p[2] for p in r) / len(r)
        lit = 0.40 + 0.70 * max(0.0, sum(a * b for a, b in zip(nrm, L)))
        members.append([layer, obj, depth, is_cap, r, col, lit, al])
        if is_cap:                                     # a slab ends with its cap: each organ is drawn as one unit
            for m in members:
                m.append((round(poly[0][2], 2), depth))  # organs in a plane further back first, then by depth
                faces.append(m)
            obj, members = obj + 1, []
    zs = [f[2] for f in faces]; z0, z1 = min(zs), max(zs)
    # the head first; then organ by organ, far first; inside an organ its sides (far first), its front face last
    faces.sort(key=lambda f: (f[0], f[8], f[1], f[3], f[2]))
    faces = [(f[0], f[2], f[3], f[4], f[5], f[6], f[7]) for f in faces]
    BG = (31, 31, 32)
    gid = "t3d%d" % (int(cx * 7 + cy * 13) % 100000)
    out = ['<defs>'
           '<linearGradient id="%s_cap" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.16"/>'
           '<stop offset="0.55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.28"/></linearGradient>'
           '<linearGradient id="%s_rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s" stop-opacity="0.95"/>'
           '<stop offset="0.6" stop-color="%s" stop-opacity="0.25"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
           '</defs>' % (gid, gid, _hx(acc), _hx(acc), _hx(acc))]
    for layer, depth, is_cap, r, col, lit, al in faces:
        fog = 0.45 * (z1 - depth) / max(z1 - z0, 1e-6)  # far surfaces sink into the panel: depth
        c = tuple(int(BG[i] * fog + min(255, col[i] * lit) * (1 - fog)) for i in range(3))
        d = "M" + " L".join("%.2f %.2f" % (proj(p)[0] * S, proj(p)[1] * S) for p in r) + " Z"
        out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>'
                   % (d, _hx(c, al), _hx(c, al), 0.3 * S))
        if is_cap:
            out.append('<path d="%s" fill="url(#%s_cap)"/>' % (d, gid))      # soft light across each front face
        if layer == 0 and is_cap:
            out.append('<path d="%s" fill="none" stroke="url(#%s_rim)" stroke-width="%.2f" stroke-linejoin="round"/>'
                       % (d, gid, 0.7 * S))                                # the rim light on the head's cut edge
    sh = "M" + " L".join("%.2f %.2f" % (x * S, y * S) for x, y in glow["sheen"])
    out.append('<path d="%s" fill="none" stroke="rgba(255,236,228,0.16)" stroke-width="%.2f" stroke-linecap="round"/>' % (sh, size * 0.012 * S))
    # the breath: air rising through the airway, a soft glow (stacked strokes, no blur); brighter with more breath
    br = max(0.0, min(1.0, glow["breath"]))
    dl = "M" + " L".join("%.2f %.2f" % (x * S, y * S) for x, y in glow["line"])
    core = tuple(min(255, int(c * 0.35 + 255 * 0.65)) for c in acc)   # the glow's core: the accent lifted toward white
    for w, a, c in ((6.0, 0.07, acc), (3.6, 0.13, acc), (2.0, 0.26, core), (0.9, 0.8, core)):
        out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round"/>'
                   % (dl, _hx(c, a * (0.2 + 0.8 * br)), w * S * (0.6 + 0.6 * br)))
    # the folds at the larynx: air leaking through open folds shows as a haze (breathy); pressed folds, a tight point
    lx, ly_ = glow["larynx"]
    leak = (1.0 - glow["folds"]) / 2                                   # 0 pressed .. 1 breathy
    for k in range(8):                                                 # a soft haze: many faint discs, no rings
        rad = size * (0.010 + 0.007 * k) * (0.3 + 1.0 * leak)
        out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (lx * S, ly_ * S, rad * S, _hx(core, 0.07 * (0.3 + 0.7 * leak))))
    out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (lx * S, ly_ * S, size * 0.011 * S, _hx(core, 0.85)))
    # the neck fades into the panel (it continues into a body, it is not cut off): a vertical gradient in the panel's
    # colour drawn over the lower neck, from clear where the neck meets the jaw to solid below its last point
    # (an overlay, not a mask: the device's painter has gradients but no masks)
    ys = [proj(p)[1] for _, _, _, r, _, _, _ in faces for p in r]
    y_top = proj(_rot((2.0, -0.2 if mri is not None else -3.6, -1.7)))[1]
    y_end = max(ys) + 1.0
    y_solid = proj(_rot((0.0, -8.8, -1.7)))[1]
    out.append('<defs><linearGradient id="%s_fade" x1="0" y1="%.1f" x2="0" y2="%.1f" gradientUnits="userSpaceOnUse">'
               '<stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="0.85" stop-color="%s" stop-opacity="1"/>'
               '<stop offset="1" stop-color="%s" stop-opacity="1"/></linearGradient></defs>'
               % (gid, y_top * S, y_solid * S, _hx(panel), _hx(panel), _hx(panel)))
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%s_fade)"/>'
               % ((cx - size) * S, y_top * S, 2 * size * S, (y_end - y_top) * S, gid))
    return "\n".join(out)
