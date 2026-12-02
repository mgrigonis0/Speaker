"""The small TRACT accent for the device (2026-12-02, mockup 03): the model's own midsagittal organs (the MRI back wall
and palate, the tongue contour, lips, incisor, larynx) extruded into thin slabs and seen turned toward the user and
tilted down, flat-shaded in the theme's greys with the accent on the tongue only. Pure geometry -> SVG paths, so the
same code can later move to the device's C++ painter (polygons + flat fills).

    svg = tract3d.draw(frame, cx, cy, size, accent_rgb, S)     frame: outer / inner / incisor / lip_h (tract_frames_01.json)
"""
import math

YAW, PITCH = math.radians(32), math.radians(-16)   # turned toward the viewer, looked at from slightly above
LIGHT = (-0.35, 0.75, 0.55)                         # from the upper left, in front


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


def draw(fr, cx, cy, size, acc, S, grey=(190, 189, 192), dark=(70, 70, 74)):
    """-> an SVG fragment: the organs fitted into a size x size box centred at (cx, cy) (device px)"""
    outer, inner, inc, lh = fr["outer"], fr["inner"], fr["incisor"], fr["lip_h"]
    bottom = -2.4
    D = 1.6                                            # slab half-depth, cm (a display choice, not anatomy)
    parts = []                                         # (polygon in 3D, colour, alpha)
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
    q, cap = _slab(body, -D, 0.0)
    parts += [(qq, acc, 1.0) for qq in q] + [(cap, acc, 1.0)]
    # the larynx: a short ring at the bottom of the airway (grey), its folds an accent line
    gx = (outer[-1][0] + inner[-1][0]) / 2
    ring = [(gx + 0.75 * math.cos(a), bottom + 0.35 + 0.35 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
    q, cap = _slab(ring, -D * 0.8, 0.0)
    parts += [(qq, grey, 1.0) for qq in q] + [(cap, dark, 1.0)]
    # the lips and the upper incisor
    for sgn in (1, -1):
        yc = inc[1] - 0.2 + sgn * (lh / 2 + 0.3)
        lip = [(inc[0] + 0.1 + 1.4 * math.cos(a) * 0.5 + 0.7, yc + 0.32 * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
        q, cap = _slab(lip, -D * 0.8, 0.0)
        parts += [(qq, grey, 1.0) for qq in q] + [(cap, grey, 1.0)]
    tooth = [(inc[0] - 0.18, inc[1] + 0.9), (inc[0] + 0.18, inc[1] + 0.9), (inc[0] + 0.12, inc[1]), (inc[0] - 0.12, inc[1])]
    q, cap = _slab(tooth, -D * 0.7, 0.0)
    parts += [(qq, (235, 234, 236), 1.0) for qq in q] + [(cap, (235, 234, 236), 1.0)]

    # project: fit the rotated cloud into the box
    pts = [_rot(p) for poly, _, _ in parts for p in poly]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    sc = size / max(max(xs) - min(xs), max(ys) - min(ys))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    proj = lambda p: (cx + (p[0] - mx) * sc, cy - (p[1] - my) * sc)

    faces = []
    for poly, col, al in parts:
        r = [_rot(p) for p in poly]
        nrm = _normal(r) if len(r) >= 3 else (0, 0, 1)
        if nrm[2] < 0:
            nrm = tuple(-a for a in nrm)               # winding varies: face the viewer
        is_cap = len(poly) > 4
        depth = sum(p[2] for p in r) / len(r) + (0.05 if is_cap else 0.0)
        lit = 0.45 + 0.55 * max(0.0, sum(a * b for a, b in zip(nrm, L)))
        faces.append((depth, is_cap, r, _shade(col, lit), al))
    faces.sort(key=lambda f: f[0])                     # painter's order: far first (a cap just after its sides)
    out = []
    for depth, is_cap, r, col, al in faces:
        d = "M" + " L".join("%.2f %.2f" % (proj(p)[0] * S, proj(p)[1] * S) for p in r) + " Z"
        out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>'
                   % (d, _hx(col, al), _hx(col, al), 0.25 * S))
    return "\n".join(out)
