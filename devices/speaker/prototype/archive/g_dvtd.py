"""Phase G-a.2 / G-a.3 (revised 2026-11-03): the Dresden Vocal Tract Dataset (Birkholz et al. 2020, Sci Data, doi 10.1038/s41597-020-00597-w, CC0; data in
DVTD_DIR, default /home/claude/data/dvtd, fetched by tools/fetch_phase_data.sh). Subject 1 man, subject 2 woman.

This file: geometry only.
- area function from the 3D airway surface: centre line by fast marching from the glottis opening (wavefront
  centroids every 1 mm, smoothed), the closed surface cut perpendicular to the centre line every 2.5 mm, area of the
  cut polygon that holds the centre point (side cavities that separate in a cut are left out; declared method);
- the midsagittal outline: the surface cut by the plane that best fits the centre line, in a 2D frame with y up
  (glottis -> pharynx) and x forward (toward the lips), cm.
Cache: DVTD_DIR/cache/<model>.npz. Run: python3 g_dvtd.py [subject] (all vowels of that subject, or both)."""
import os, sys, ast, json
import numpy as np

DV = os.environ.get('DVTD_DIR', '/home/claude/data/dvtd')
CACHE = os.path.join(DV, 'cache')
PITCH = 0.5        # mm voxel size for the centre line
STEP = 2.5         # mm between cuts
VOWELS = ['01-bahn-tense-a', '02-beet-tense-e', '03-tiere-tense-i', '04-boote-tense-o', '05-bude-tense-u',
          '06-laehmung-tense-ae', '07-hoehle-tense-oe', '08-guete-tense-y', '15-bass-lax-a', '16-bett-lax-ae',
          '17-mit-lax-i', '18-offen-lax-o', '19-butter-lax-u', '20-muetter-lax-y', '21-goetter-lax-oe', '22-ehe-schwa']


def model_name(subj, v):
    return 's%d-%s' % (subj, v)


def path(subj, v, suffix):
    m = model_name(subj, v)
    return os.path.join(DV, 'subject-%d' % subj, m, '%s-%s' % (m, suffix))


def lip_points():
    """lip-opening centres from misc/model_names.py, read as data (ast), not executed"""
    src = open(os.path.join(DV, 'misc', 'model_names.py')).read()
    i = src.index('MODEL_NAME'); j = src.index('{', i)
    return ast.literal_eval(src[j:])


def _loops(m):
    """boundary loops of an open mesh: list of (n, 3) vertex arrays"""
    import trimesh
    out = m.outline()
    return [out.vertices[e.points] for e in out.entities]


def centreline(subj, v):
    import trimesh, skfmm
    from scipy.signal import savgol_filter
    m = trimesh.load(path(subj, v, 'inner-surface.stl'))
    mc = trimesh.load(path(subj, v, 'inner-surface-closed.stl'))
    lp = np.array(lip_points()['subject-%d' % subj][model_name(subj, v)])
    L = sorted(_loops(m), key=len)[-2:]        # glottis + lips; some meshes have tiny extra holes (2-4 vertices)
    cen = [l.mean(0) for l in L]
    il = int(np.argmin([np.linalg.norm(c - lp) for c in cen]))
    lips, glot = cen[il], cen[1 - il]
    gl_loop = L[1 - il]
    vox = mc.voxelized(PITCH).fill()
    inside = vox.matrix.copy()
    T = vox.transform
    idx = np.argwhere(inside)
    xyz = trimesh.transform_points(idx.astype(float), T)
    # start set: inside voxels within 1 mm of the glottis opening plane and within its loop radius
    nrm = np.linalg.svd(gl_loop - glot)[2][2]
    rad = np.max(np.linalg.norm(gl_loop - glot, axis=1))
    d_pl = np.abs((xyz - glot) @ nrm); d_ax = np.linalg.norm((xyz - glot) - np.outer((xyz - glot) @ nrm, nrm), axis=1)
    start = (d_pl < 1.0) & (d_ax < rad)
    phi = np.ones(inside.shape)
    phi[tuple(idx[start].T)] = -1
    # centre line = the quickest path from the glottis to the lips when travel is fast far from the walls (speed =
    # wall distance^2): it follows the middle of the main airway and does not enter side pockets (piriform fossae,
    # valleculae), which wavefront centroids did
    import scipy.ndimage as nd
    DT = nd.distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1, 1:-1] * PITCH
    speed = np.maximum(DT, 0.05) ** 2
    TT = np.asarray(np.ma.filled(skfmm.travel_time(np.ma.MaskedArray(phi, ~inside), speed, dx=PITCH), np.inf))
    cur = tuple(idx[np.argmin(np.linalg.norm(xyz - lips, axis=1))])
    nb = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)])
    path_ = [cur]
    for _ in range(100000):
        c = np.array(cur)
        cand = c + nb
        ok = np.all((cand >= 0) & (cand < np.array(inside.shape)), axis=1)
        cand = cand[ok]
        tv = TT[tuple(cand.T)]
        k = int(np.argmin(tv))
        if tv[k] >= TT[cur] or TT[cur] <= 0: break
        cur = tuple(cand[k]); path_.append(cur)
    P = trimesh.transform_points(np.array(path_[::-1], float), T)
    P = np.vstack([glot, P, lips])
    s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.arange(0, s0[-1], 0.5)
    P = np.c_[[np.interp(u, s0, P[:, i]) for i in range(3)]].T
    Ps = savgol_filter(P, 11, 2, axis=0); Ps[0], Ps[-1] = glot, lips      # 0.55 cm window: smooths voxel steps; wider windows cut corners in bends (shorter tract, resonances high): 41 -> 11 chosen on the man only (2026-11-03), woman held out
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Ps, axis=0), axis=1))]
    t = np.arange(0, s[-1] + 1e-9, STEP)
    C = np.c_[[np.interp(t, s, Ps[:, i]) for i in range(3)]].T
    return mc, C, t


def areas(mc, C):
    import trimesh
    from shapely.geometry import Point
    tan = np.gradient(C, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    A = np.zeros(len(C))
    for i, (p, n) in enumerate(zip(C, tan)):
        sec = mc.section(plane_origin=p, plane_normal=n)
        if sec is None: continue
        pl, to3 = sec.to_2D()          # 2D path in the plane; to3 maps 2D -> 3D
        o = trimesh.transform_points(p[None], np.linalg.inv(to3))[0, :2]
        polys = pl.polygons_full
        if not len(polys): continue
        hit = [q for q in polys if q.contains(Point(o))]
        q = hit[0] if hit else min(polys, key=lambda q: q.distance(Point(o)))
        A[i] = q.area
    return A / 100.0                    # mm^2 -> cm^2


def midsagittal(mc, C):
    """outline of the airway in the plane that best fits the centre line: 2D points (cm), x forward, y up"""
    import trimesh
    c0 = C.mean(0)
    nrm = np.linalg.svd(C - c0)[2][2]
    up = C[int(0.35 * (len(C) - 1))] - C[0]; up -= nrm * (up @ nrm); up /= np.linalg.norm(up)
    fw = (C[-1] - C[0]); fw -= nrm * (fw @ nrm) + up * (fw @ up); fw /= np.linalg.norm(fw)
    sec = mc.section(plane_origin=c0, plane_normal=nrm)
    pl, to3 = sec.to_2D()
    polys = sorted(pl.polygons_full, key=lambda q: -q.area)
    ring = np.array(polys[0].exterior.coords)
    X = trimesh.transform_points(np.c_[ring, np.zeros(len(ring))], to3)
    proj = lambda Y: np.c_[(Y - C[0]) @ fw, (Y - C[0]) @ up] / 10.0
    return proj(X), proj(C), nrm


def load(subj, v, redo=False):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, model_name(subj, v) + '.npz')
    if os.path.exists(f) and not redo:
        z = np.load(f); return {k: z[k] for k in z.files}
    mc, C, t = centreline(subj, v)
    A = areas(mc, C)
    ms, mc2d, nrm = midsagittal(mc, C)
    r = dict(area=A, s=t / 10.0, centre=C, mid=ms, mid_centre=mc2d)
    np.savez(f, **r)
    return r


def vvtf(subj, v, kind='measured'):
    d = np.loadtxt(path(subj, v, 'vvtf-%s.txt' % kind), skiprows=1)
    return d[:, 0], d[:, 1]


if __name__ == '__main__':
    subs = [int(sys.argv[1])] if len(sys.argv) > 1 else [1, 2]
    vs = sys.argv[2].split(',') if len(sys.argv) > 2 else VOWELS
    for s in subs:
        for v in vs:
            r = load(s, v)
            a = r['area']
            print('s%d %-22s L %.1f cm  A min %.2f max %.2f  zero cuts %d' %
                  (s, v, r['s'][-1], a[a > 0].min(), a.max(), int((a == 0).sum())), flush=True)
