"""Which points lie inside a polygon (our own; replaces matplotlib.path.Path(poly).contains_points on the render path).

The crossings test (Haines, "Point in Polygon Strategies", Graphics Gems IV, 1994): a ray from the point toward +x
crosses the polygon's edges an odd number of times when the point is inside. The polygon is closed (last vertex back
to the first). Written as matplotlib's own point_in_path does it (the same comparisons, the same half-open rule at
vertices: an edge counts when one end is >= the point's y and the other is not), so the answers are identical, points
on an edge included: tools/core checks it against matplotlib where that is installed (polygon_check in polygon.py)."""
import numpy as np


def contains_points(poly, pts):
    """poly: (n, 2) vertices; pts: (m, 2) -> (m,) bool, True where the point is inside"""
    poly = np.asarray(poly, float); pts = np.asarray(pts, float)
    tx = pts[:, 0]; ty = pts[:, 1]
    inside = np.zeros(len(pts), bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i - 1]          # the edge from the previous vertex (the closing edge first)
        x1, y1 = poly[i]
        yflag0 = y0 >= ty
        yflag1 = y1 >= ty
        cross = yflag0 != yflag1
        if not cross.any():
            continue
        # matplotlib (_path.h point_in_path_impl): ((vty1 - ty) * (vtx0 - vtx1) >= (vtx1 - tx) * (vty0 - vty1)) == yflag1
        test = ((y1 - ty) * (x0 - x1) >= (x1 - tx) * (y0 - y1)) == yflag1
        inside ^= cross & test
    return inside


def polygon_check(trials=2000, seed=1):
    """ours == matplotlib on random polygons and points (also on vertices and edges); -> number of disagreements"""
    from matplotlib.path import Path
    rng = np.random.default_rng(seed); bad = 0
    for _ in range(trials):
        n = rng.integers(3, 40)
        poly = np.round(rng.normal(size=(n, 2)) * 3, int(rng.integers(0, 3)))
        pts = np.round(rng.normal(size=(200, 2)) * 3, int(rng.integers(0, 3)))
        pts = np.vstack([pts, poly, 0.5 * (poly + np.roll(poly, 1, 0))])
        bad += int((contains_points(poly, pts) != Path(poly).contains_points(pts)).sum())
    return bad


if __name__ == '__main__':
    print('disagreements with matplotlib:', polygon_check())
