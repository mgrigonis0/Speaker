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


def _normal(q):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = q[0], q[1], q[2]
    u = (bx - ax, by - ay, bz - az); v = (cx - ax, cy - ay, cz - az)
    return _norm((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]))


def draw(fr, cx, cy, size, acc, S, grey=(190, 189, 192), dark=(70, 70, 74), panel=(31, 31, 32)):
    """-> an SVG fragment: the organs fitted into a size x size box centred at (cx, cy) (device px)"""
    outer, inner, inc, lh = fr["outer"], fr["inner"], fr["incisor"], fr["lip_h"]
    bottom = -2.4
    D = 1.6                                            # slab half-depth, cm (a display choice, not anatomy)
    parts = []                                         # (polygon in 3D, colour, alpha)
    head = []                                          # drawn first, faint: the head the organs sit in
    # the head in profile, cm, in the model's frame (incisor ~ (8.5, 4.9), palate top ~7.5, larynx ~ -2.4): proportions
    # from adult male head anthropometry, a display shape only (the model has no skin, skull or spine)
    prof = [(4.4, -9.0), (4.9, -4.2), (5.7, -2.6), (5.6, -1.6), (6.4, -0.9), (8.4, -0.4), (9.9, 0.2), (10.4, 1.3),
            (10.2, 2.3), (9.9, 2.7), (10.5, 3.5), (10.4, 4.3), (10.0, 4.7), (10.6, 5.2), (10.6, 6.2), (10.3, 6.8),
            (11.2, 7.0), (12.3, 7.7), (12.2, 8.3), (11.2, 9.8), (10.4, 11.1), (10.9, 12.2), (10.8, 13.6), (10.4, 15.2),
            (9.2, 17.1), (6.0, 19.0), (1.0, 19.7), (-4.0, 18.6), (-7.4, 15.6), (-8.6, 11.5), (-8.2, 7.6), (-6.4, 4.6),
            (-5.2, 2.0), (-4.8, -9.0)]
    prof = _catmull(prof, 5, closed=True)
    q, cap = _slab(prof, -3.4, 0.0)
    head += [(qq, (78, 77, 82), 1.0) for qq in q] + [(cap, (46, 46, 49), 1.0)]
    # the neck vertebrae behind the throat
    for k in range(4):
        yb = -7.4 + k * 2.2
        vb = _catmull([(-3.0, yb + 0.1), (-1.5, yb + 0.15), (-1.35, yb + 0.8), (-1.5, yb + 1.45), (-3.0, yb + 1.5), (-3.15, yb + 0.8)], 3, closed=True)
        q, cap = _slab(vb, -1.2, 0.0)
        parts += [(qq, (88, 87, 92), 1.0) for qq in q] + [(cap, (92, 91, 96), 1.0)]
    # the lower incisor
    ly = inc[1] - 0.35 - lh
    lt = [(inc[0] - 0.35, ly), (inc[0] - 0.05, ly), (inc[0] + 0.05, ly - 0.85), (inc[0] - 0.3, ly - 0.85)]
    q, cap = _slab(lt, -D * 0.7, 0.0)
    parts += [(qq, (235, 234, 236), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]
    # the head behind the airway: the palate / back wall as a thin shell 0.5 cm thick above / behind the outer wall
    shell = _smooth([tuple(p) for p in outer], 4)
    off = []
    for i, (x, y) in enumerate(shell):                 # offset outward (up / back) by 0.5 cm along the local normal
        a = shell[max(0, i - 1)]; b = shell[min(len(shell) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, ty) or 1
        off.append((x - ty / n * 0.5, y + tx / n * 0.5))
    wall = shell + off[::-1]
    q, cap = _slab(wall, -D, 0.0)
    parts += [(qq, grey, 1.0) for qq in q] + [(cap, grey, 1.0)]
    # the tongue and the floor of the mouth, down to the larynx: the organ that moves (accent)
    tip = inner[0]
    con = [tuple(p) for p in inner if p[1] > bottom + 0.6]          # the contour, tip -> root, above the larynx
    root = con[-1]
    under = (tip[0] - 0.3, tip[1] - 1.2)                              # under the tip: the floor of the mouth
    body = con + _curve(root, (root[0] + 0.3, -0.6), (root[0] + 2.2, 0.4)) + [(root[0] + 2.2, 0.4)] \
        + _curve((root[0] + 2.2, 0.4), (under[0] - 1.0, 0.4), under) + [under]
    q, cap = _slab(_catmull(body[::2], 3, closed=True), -D, 0.0)
    parts += [(qq, acc, 1.0) for qq in q] + [(cap, acc, 1.0)]
    # the larynx: a short ring at the bottom of the airway (grey), its folds an accent line
    gx = (outer[-1][0] + inner[-1][0]) / 2
    ring = [(gx + 0.75 * math.cos(a), bottom + 0.35 + 0.35 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
    q, cap = _slab(ring, -D * 0.8, 0.0)
    parts += [(qq, grey, 1.0) for qq in q] + [(cap, dark, 1.0)]
    # the lips and the upper incisor
    for sgn in (1, -1):
        yc = inc[1] - 0.2 + sgn * (lh / 2 + 0.3)
        lip = [(inc[0] + 0.35 + 0.65 * math.cos(a) + 0.65, yc + 0.34 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
        q, cap = _slab(lip, -D * 0.8, 0.0)
        parts += [(qq, grey, 1.0) for qq in q] + [(cap, grey, 1.0)]
    tooth = [(inc[0] - 0.18, inc[1] + 0.9), (inc[0] + 0.18, inc[1] + 0.9), (inc[0] + 0.12, inc[1]), (inc[0] - 0.12, inc[1])]
    q, cap = _slab(tooth, -D * 0.7, 0.0)
    parts += [(qq, (235, 234, 236), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]

    # project: fit the rotated cloud into the box
    pts = [_rot(p) for poly, _, _ in head + parts for p in poly]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    sc = size / max(max(xs) - min(xs), max(ys) - min(ys))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    proj = lambda p: (cx + (p[0] - mx) * sc, cy - (p[1] - my) * sc)

    faces = []
    for layer, group in ((0, head), (1, parts)):
      for poly, col, al in group:
        r = [_rot(p) for p in poly]
        nrm = _normal(r) if len(r) >= 3 else (0, 0, 1)
        if nrm[2] < 0:
            nrm = tuple(-a for a in nrm)               # winding varies: face the viewer
        is_cap = len(poly) > 4
        depth = sum(p[2] for p in r) / len(r) + (0.05 if is_cap else 0.0)
        lit = 0.40 + 0.70 * max(0.0, sum(a * b for a, b in zip(nrm, L)))
        faces.append((layer, depth, is_cap, r, col, lit, al))
    zs = [f[1] for f in faces]; z0, z1 = min(zs), max(zs)
    faces.sort(key=lambda f: (f[0], f[1]))             # the head first; then far first (a cap just after its sides)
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
    # the neck fades into the panel (it continues into a body, it is not cut off): a vertical gradient in the panel's
    # colour drawn over the lower neck, from clear where the neck meets the jaw to solid below its last point
    # (an overlay, not a mask: the device's painter has gradients but no masks)
    ys = [proj(p)[1] for _, _, _, r, _, _, _ in faces for p in r]
    y_top = proj(_rot((2.0, -3.6, -1.7)))[1]
    y_end = max(ys) + 1.0
    out.append('<defs><linearGradient id="%s_fade" x1="0" y1="%.1f" x2="0" y2="%.1f" gradientUnits="userSpaceOnUse">'
               '<stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="0.75" stop-color="%s" stop-opacity="1"/>'
               '<stop offset="1" stop-color="%s" stop-opacity="1"/></linearGradient></defs>'
               % (gid, y_top * S, y_end * S, _hx(panel), _hx(panel), _hx(panel)))
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%s_fade)"/>'
               % ((cx - size) * S, y_top * S, 2 * size * S, (y_end - y_top) * S, gid))
    return "\n".join(out)
