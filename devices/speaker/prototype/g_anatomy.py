"""Phase G-a1: measured midsagittal anatomy from real-time MRI outlines (Ruthven et al. 2023, Zenodo 10046815, CC BY 4.0:
5 adults, 392 frames of counting 1-10, hand-labelled classes 1 head (hard palate, upper lip, posterior pharyngeal wall),
2 soft palate, 3 jaw (lower lip, floor), 4 tongue (+ epiglottis, hyoid), 5 vocal tract (airway), 6 tooth space;
pixel 1.17 mm).
For each subject: the fixed outer wall (head pixels touching the airway in any frame, ordered by angle around the
airway's centroid) and, per frame, the inner wall (tongue / jaw / tooth-space pixels touching the airway) and the
soft palate. Coordinates in cm, x forward (toward the lips), y up; origin at the bottom of the labelled posterior
pharyngeal wall. Output: out/g_anatomy.npz-style json (renders/g_anatomy.json) + fig/g_anatomy.png.
The labels stop near the epiglottis: the lowest ~3 cm (lower pharynx, larynx) is not in this data."""
import os, glob, json
import numpy as np
import scipy.io as sio
import scipy.ndimage as nd

RV = os.environ.get('RUTHVEN_DIR', '/home/claude/data/ruthven/data')
HERE = os.path.dirname(os.path.abspath(__file__))
PX = 0.117  # cm per pixel (reconstructed 1.17 mm)


def masks(s):
    fs = sorted(glob.glob(os.path.join(RV, 'GT_Segmentations', 'Subject%d' % s, 'mask_*.mat')),
                key=lambda f: int(f.rsplit('_', 1)[1].split('.')[0]))
    return [sio.loadmat(f)['mask_frame'] for f in fs]


def border(m, cls, other):
    """pixels of class set `cls` touching class set `other`"""
    a = np.isin(m, cls); b = nd.binary_dilation(np.isin(m, other))
    return a & b


def to_cm(pts, origin):
    """(row, col) pixel -> (x, y) cm; x = -(col offset)?? : image x grows to the back of the head, y down."""
    r, c = pts[:, 0], pts[:, 1]
    # in these images the face is on the LEFT: forward = decreasing column; up = decreasing row
    x = -(c - origin[1]) * PX
    y = -(r - origin[0]) * PX
    return np.c_[x, y]


def subject(s):
    M = masks(s)
    acc_wall = np.zeros(M[0].shape); air_all = np.zeros(M[0].shape, bool)
    for m in M:
        acc_wall += border(m, [1], [5]); air_all |= (m == 5)
    wall = acc_wall > 0.2 * len(M)
    # origin: lowest labelled posterior-wall pixel (max row among wall pixels in the back half)
    rr, cc = np.where(wall)
    back = cc > np.median(cc)
    k = np.argmax(rr * back)
    origin = (rr[k], cc[k])
    cen = np.array(np.where(air_all)).mean(1)
    def order(pts):
        ang = np.arctan2(-(pts[:, 0] - cen[0]), -(pts[:, 1] - cen[1]))      # angle seen from the centroid
        return pts[np.argsort(ang)]
    W = to_cm(order(np.c_[rr, cc]), origin)
    frames = []
    for m in M:
        t = border(m, [3, 4, 6], [5]); v = border(m, [2], [5])
        tp = np.c_[np.where(t)]; vp = np.c_[np.where(v)]
        frames.append(dict(tongue=to_cm(order(tp), origin).round(3).tolist() if len(tp) else [],
                           velum=to_cm(order(vp), origin).round(3).tolist() if len(vp) else []))
    return dict(subject=s, wall=W.round(3).tolist(), centroid=to_cm(cen[None, :], origin)[0].round(3).tolist(),
                frames=frames)


def main():
    res = {'source': 'Ruthven et al. 2023 (Zenodo 10046815, CC BY 4.0): hand-labelled rt-MRI midsagittal masks',
           'px_cm': PX, 'subjects': [subject(s) for s in range(1, 6)]}
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'g_anatomy.json'), 'w'))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 5, figsize=(25, 5), sharey=True)
    for a, S in zip(ax, res['subjects']):
        W = np.array(S['wall']); a.plot(W[:, 0], W[:, 1], 'r.', ms=2)
        for f in S['frames'][::6]:
            T = np.array(f['tongue'])
            if len(T): a.plot(T[:, 0], T[:, 1], 'b.', ms=0.6, alpha=0.4)
        a.set_aspect('equal'); a.set_title('subject %d' % S['subject']); a.grid(lw=0.3)
    fig.savefig(os.path.join(HERE, '..', 'research', 'fig', 'g_anatomy.png'), dpi=70)
    for S in res['subjects']:
        W = np.array(S['wall'])
        print('S%d wall x %.1f..%.1f  y %.1f..%.1f cm' % (S['subject'], W[:, 0].min(), W[:, 0].max(), W[:, 1].min(), W[:, 1].max()))


if __name__ == '__main__':
    main()
