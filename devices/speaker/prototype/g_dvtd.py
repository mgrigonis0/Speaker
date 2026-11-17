"""C3 (2026-11-17): area functions of the Dresden Vocal Tract Dataset tracts (Birkholz et al. 2020, CC0; teeth from
dental casts are part of the segmented airway). Teeth included, so the incisor gap is in the area function.

Method: the open inner surface's two boundary loops are the glottis and the lip opening. The closed surface is voxelized
(0.5 mm), a centreline is found as the least-cost voxel path glottis -> lips with cost 1 / (distance to the wall)^2
(it keeps to the middle), and smoothed. The mesh is cut by planes normal to the centreline every 1 mm; the area of the
cut's polygon that contains the centreline point is the cross-section.

    python3 g_dvtd.py s1 11-bass-s 12-schoen-sh 10-fahrt-f    -> research/runs/c3/dvtd_<subject>_<sound>.json
"""
import os, sys, json
import numpy as np

D = os.environ.get('DVTD_DIR', '/home/claude/data/dvtd')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 'c3')


def ends(m):
    import trimesh.grouping as g, networkx as nx
    e = m.edges_sorted; be = e[g.group_rows(e, require_count=1)]
    G = nx.Graph(); G.add_edges_from(be)
    loops = sorted([m.vertices[list(c)] for c in nx.connected_components(G)], key=len)
    loops = [L for L in loops if len(L) > 20][-2:]
    # the lip opening is the wider loop
    loops.sort(key=lambda P: np.ptp(P, 0).max())
    return loops[0].mean(0), loops[1].mean(0), loops[1]


def centreline(mc, a, b, pitch=0.5):
    from scipy import ndimage as nd
    from skimage.graph import MCP_Geometric
    vg = mc.voxelized(pitch).fill()
    M = vg.matrix; T = vg.transform
    dt = nd.distance_transform_edt(M) * pitch
    cost = np.where(M, 1.0 / (dt + 0.25) ** 2, np.inf)
    inv = np.linalg.inv(T)
    def idx(p):
        q = (inv @ np.r_[p, 1.0])[:3]; q = np.round(q).astype(int)
        q = np.clip(q, 0, np.array(M.shape) - 1)
        if not M[tuple(q)]:          # nearest inside voxel
            ins = np.argwhere(M); q = ins[np.argmin(((ins - q) ** 2).sum(1))]
        return tuple(q)
    mcp = MCP_Geometric(cost)
    mcp.find_costs([idx(a)], [idx(b)])
    path = np.array(mcp.traceback(idx(b)))
    P = (T @ np.c_[path, np.ones(len(path))].T).T[:, :3]
    # smooth and resample at 1 mm
    from scipy.ndimage import gaussian_filter1d
    P = gaussian_filter1d(P, 4, axis=0, mode='nearest')
    P = np.vstack([a, P, b])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    ss = np.arange(0, s[-1], 1.0)
    return np.c_[[np.interp(ss, s, P[:, k]) for k in range(3)]].T, ss


def areas(mc, P):
    from shapely.geometry import Point
    out = []
    for i in range(len(P)):
        t = P[min(i + 2, len(P) - 1)] - P[max(i - 2, 0)]; t /= np.linalg.norm(t)
        sec = mc.section(plane_origin=P[i], plane_normal=t)
        a = np.nan
        if sec is not None:
            p2, M = sec.to_planar()
            o = (np.linalg.inv(M) @ np.r_[P[i], 1.0])[:2]
            for poly in p2.polygons_full:
                if poly.contains(Point(o)):
                    a = poly.area; break
            else:
                if len(p2.polygons_full):
                    d = [poly.distance(Point(o)) for poly in p2.polygons_full]
                    a = p2.polygons_full[int(np.argmin(d))].area
        out.append(a / 100.0)                    # mm^2 -> cm^2
    return np.array(out)


def run(sub, snd):
    import trimesh
    base = os.path.join(D, 'subject-%s' % sub[1], '%s-%s' % (sub, snd), '%s-%s' % (sub, snd))
    mo = trimesh.load(base + '-inner-surface.stl'); mc = trimesh.load(base + '-inner-surface-closed.stl')
    g, l, lip_loop = ends(mo)
    P, s = centreline(mc, g, l)
    A = areas(mc, P)
    ok = np.isfinite(A)
    A = np.interp(s, s[ok], A[ok])
    lip_open = None
    try:   # the lip opening's own area (the boundary loop projected on its best-fit plane)
        from shapely.geometry import Polygon
        c = lip_loop.mean(0); u, sv, vt = np.linalg.svd(lip_loop - c)
        xy = (lip_loop - c) @ vt[:2].T
        ang = np.arctan2(xy[:, 1], xy[:, 0]); lip_open = Polygon(xy[np.argsort(ang)]).area / 100.0
    except Exception:
        pass
    r = dict(subject=sub, sound=snd, x_cm=(s / 10.0).round(2).tolist(), A_cm2=np.round(A, 4).tolist(),
             length_cm=float(s[-1] / 10.0), lip_opening_cm2=lip_open, centreline_mm=np.round(P, 2).tolist())
    os.makedirs(OUT, exist_ok=True)
    json.dump(r, open(os.path.join(OUT, 'dvtd_%s_%s.json' % (sub, snd)), 'w'))
    return r


if __name__ == '__main__':
    sub = sys.argv[1]
    for snd in sys.argv[2:]:
        r = run(sub, snd)
        A = np.array(r['A_cm2']); x = np.array(r['x_cm'])
        print(snd, 'L %.1f cm, min %.3f cm2 at %.1f cm from the lips, lip opening %s cm2' % (
            r['length_cm'], A.min(), r['length_cm'] - x[np.argmin(A)], None if r['lip_opening_cm2'] is None else round(r['lip_opening_cm2'], 2)))
        print('   last 3 cm (1 mm steps, lips last):', np.round(A[-30:], 2).tolist())
