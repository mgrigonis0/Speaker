"""Phase G-a2: midsagittal geometry -> area function (glottis -> lips) for the acoustic network.

Anatomy (per person, measured): the oral-airway outer wall with the velum raised = head + soft-palate pixels touching
the oral airway in the frames labelled velopharyngeal closure (Ruthven et al. 2023 masks; the nasopharynx is the
airway part cut off by the velum and is left out); the upper incisor edge = the front-top of the tooth-space class.
Below the labelled bottom (origin), the posterior pharyngeal wall is extended straight down to the glottis.
Inner wall: the geometric tongue (g_tongue.contour) and below it the root line continued down.
Gap -> area (published, Baer et al. 1991, JASA 89:2489, MRI of 2 men): pharynx A = 0.865 S^1.81 (sinuses excluded,
mean of the two subjects' power fits), oral cavity A = 1.27 S^1.40 (pooled); lips: A = 2.0 h^1.97 (per-plane K near
the lips ~2.0, mean exponent 1.97), length = lip thickness + protrusion.
Epilarynx (glottis to the aryepiglottic folds): a tube of measured length / area (from Story's MRI vowels, see EPI).
"""
import os, glob, json
import numpy as np
import scipy.ndimage as nd
import g_anatomy as GA
import g_tongue as GT

HERE = os.path.dirname(os.path.abspath(__file__))
PHAR = (0.865, 1.81)      # Baer 1991 Table V, sinuses excluded: TB 0.89 / 1.67, PN 0.84 / 1.95 -> mean
ORAL = (1.27, 1.40)       # Baer 1991, oral cavity pooled
LIPS = (2.0, 1.97)        # Baer 1991, per-plane K near the lips ~2.0, mean exponent 1.97
STEP = 0.25               # cm between wall sample points


def xlsx_rows(path, sheet):
    """the cell values of one worksheet (0-based) of an .xlsx, row by row from row 1 (our own reader: an .xlsx is a zip
    of XML; numbers as int / float, text as str, empty cells None; the stored values, as openpyxl's data_only=True)"""
    import re, zipfile
    import xml.etree.ElementTree as ET
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
          'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    with zipfile.ZipFile(path) as z:
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns):
                shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])))
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rid = wb.findall('m:sheets/m:sheet', ns)[sheet].get('{%s}id' % ns['r'])
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        target = next(r.get('Target') for r in rels if r.get('Id') == rid)
        target = target.lstrip('/') if target.startswith('/') else 'xl/' + target
        root = ET.fromstring(z.read(target))
    rows = []
    for row in root.findall('m:sheetData/m:row', ns):
        r = int(row.get('r')); cells = {}
        for c in row.findall('m:c', ns):
            col = 0
            for ch in re.match(r'[A-Z]+', c.get('r')).group(0): col = col * 26 + ord(ch) - 64
            v = c.find('m:v', ns); t = c.get('t')
            if t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter('{%s}t' % ns['m']))
            elif v is None: val = None
            elif t == 's': val = shared[int(v.text)]
            elif t in ('str', 'e'): val = v.text
            elif t == 'b': val = bool(int(v.text))
            else:
                f = float(v.text); val = int(f) if f.is_integer() and re.fullmatch(r'-?\d+', v.text) else f
            cells[col] = val
        while len(rows) < r - 1: rows.append(())
        rows.append(tuple(cells.get(k) for k in range(1, max(cells) + 1)) if cells else ())
    return rows


def closure_frames(s):
    rows = xlsx_rows(os.path.join(GA.RV, 'Velopharyngeal_Closure', 'velopharyngeal_closure.xlsx'), s - 1)
    return [r[0] - 1 for r in rows[1:] if len(r) > 1 and r[1] == 1]


def anatomy(s):
    """measured walls of person s in the g_anatomy coordinates (cm)."""
    M = GA.masks(s)
    acc = np.zeros(M[0].shape)
    for m in M: acc += GA.border(m, [1], [5])
    wall_all = acc > 0.2 * len(M); rr, cc = np.where(wall_all); back = cc > np.median(cc)
    k = np.argmax(rr * back); origin = (rr[k], cc[k])
    acc_w = np.zeros(M[0].shape); acc_t = []
    cf = closure_frames(s)
    used = 0
    for i in cf:
        m = M[i]; air = m == 5
        lab, n = nd.label(air)
        # the oral-pharyngeal airway = the component holding the lowest airway pixel at the back (pharynx); use the
        # frame only if that component also reaches the front (no tongue-velum contact cutting it)
        r, c = np.where(air)
        kk = np.argmax(r - 0.3 * (c < np.median(c)))
        j = lab[r[kk], c[kk]]
        comp = lab == j
        if np.where(comp)[1].min() > c.min() + 3: continue
        acc_w += np.isin(m, [1, 2]) & nd.binary_dilation(comp); used += 1
    W = acc_w >= 0.5 * max(used, 1)
    pts = np.c_[np.where(W)]
    for m in M:
        t = np.c_[np.where(m == 6)]
        if len(t): acc_t.append(GA.to_cm(t, origin))
    # upper incisor edge: per frame, the front-most tooth-space point among its top 30 %; median over frames
    inc = []
    for T in acc_t:
        top = T[T[:, 1] > np.percentile(T[:, 1], 70)]
        inc.append(top[np.argmax(top[:, 0])])
    inc = np.median(np.array(inc), 0)
    P = GA.to_cm(pts, origin)
    cen = P.mean(0) - np.array([0.0, 1.0])
    ang = np.arctan2(P[:, 1] - cen[1], P[:, 0] - cen[0])
    # order from the front (lips, angle ~0) over the top to the back and down (angle ~ -pi.. ): unwrap
    ang = np.where(ang < -np.pi / 2, ang + 2 * np.pi, ang)
    P = P[np.argsort(ang)]
    return dict(subject=s, wall=P, incisor=inc, n_closure=used)


def resample(poly, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(poly, axis=0).T))]
    t = np.arange(0, d[-1], step)
    return np.c_[np.interp(t, d, poly[:, 0]), np.interp(t, d, poly[:, 1])]


_OUTER = {}


def outer_wall(A, low=3.0):
    """wall from the upper incisor back to the glottis: drop wall points in front of the incisor, smooth, then extend
    the posterior wall straight down by `low` cm below the labelled bottom. The same anatomy gives the same wall: it is
    computed once per (wall, incisor, low) and kept (a render asked for it ~4000 times: 40 % of its time, 2026-12-02);
    the copy returned is the caller's own."""
    key = (A['wall'].tobytes(), np.asarray(A['incisor'], float).tobytes(), float(low))
    if key not in _OUTER:
        _OUTER[key] = _outer_wall(A, low)
    return _OUTER[key].copy()


def _outer_wall(A, low):
    W = A['wall']; inc = A['incisor']
    W = W[~((W[:, 0] > inc[0]) & (W[:, 1] < inc[1] + 0.4))]          # lip region handled by the lip tube
    W = np.vstack([inc[None, :], W])
    # running median to remove pixel stair steps
    k = 5; Ws = np.array([np.median(W[max(0, i - k):i + k + 1], 0) for i in range(len(W))])
    bottom = Ws[np.argmin(Ws[:, 1])]
    ext = np.c_[np.full(8, bottom[0]), np.linspace(bottom[1] - low / 8, bottom[1] - low, 8)]
    return resample(np.vstack([Ws, ext]), STEP)


def inner_wall(p, R, low=3.0):
    c = GT.contour(p, R)
    root = c[0]; c = c[::-1]                                          # tip -> body -> root
    ext = np.c_[np.full(8, root[0]), np.linspace(root[1] - low / 8, root[1] - low, 8)]
    return np.vstack([c, ext])


EPI = (float(os.environ.get('V2_EPI_L', '2.4')), float(os.environ.get('V2_EPI_A', '0.30')))   # d34: V2_EPI_A = a voice colour (narrower: the singer's ring)        # cm, cm^2: epilarynx tube, median of Story 1996's 10 vowels over the first 2.4 cm (his 2002
                          # scans are wider, 0.3-1.0 cm^2: spread to keep in mind)
LARYNX_DROP, HYPO_WIDEN = float(os.environ.get('V2_LARYNX', '0.8')), float(os.environ.get('V2_HYPO_W', '0.219'))   # d112: V2_HYPO_W for tests   # d34: V2_LARYNX (cm) = a voice colour (darker / brighter)    # singing vs speech, Mainka et al. 2015 (13 male singers)
HYPO_LEN = float(os.environ.get('V2_HYPO_LEN', '1.0'))            # cm above the epilarynx: Mainka's hypopharyngeal area is measured 10 mm above the arytenoids


def area_function(A, p, R, lip_h, lip_prot=0.0, lip_th=1.47, epi=EPI, low=3.0, sing=False, scale=None, floor=1e-3):
    """returns (areas glottis->lips, section lengths) for the acoustic network.
    sing: the singer's technique (larynx lowered, hypopharynx widened). scale: optional anatomy scaling
    dict(y=..., x=..., about=(x0, y0)) applied to both walls (female / child from published ratios).
    floor: smallest area returned (1e-3 for the network); 0 gives the true open area (0 where tissue touches,
    M14 contact element)."""
    ws = 1.0
    if sing:
        # d85: the singer's posture above is Mainka 2015's 13 MEN; female classical singers do not widen the hypopharynx
        # (they enlarge the endolaryngeal tube instead: Lyubarskaya, ..., Mainka 2024, J Voice, 11 women). V2_SING_F =
        # the woman's share of the men's posture (1 = as before); blended along the voice axis, the man unchanged.
        import sys as _s
        _v = _s.modules.get('v2'); t_ = float(np.clip(getattr(_v, 'VOICE_T', 0.0), 0.0, 1.0)) if _v else 0.0
        ws = 1.0 + t_ * (float(os.environ.get('V2_SING_F', '1')) - 1.0)
        low = low + LARYNX_DROP * ws
    O = outer_wall(A, low)
    I = inner_wall(p, R, low)
    if scale is not None:
        x0, y0 = scale['about']
        O = np.c_[x0 + (O[:, 0] - x0) * scale['x'], y0 + (O[:, 1] - y0) * scale['y']]
        I = np.c_[x0 + (I[:, 0] - x0) * scale['x'], y0 + (I[:, 1] - y0) * scale['y']]
    D = np.hypot(O[:, None, 0] - I[None, :, 0], O[:, None, 1] - I[None, :, 1])
    j = D.argmin(1); d = D[np.arange(len(O)), j]
    # contact (slice 1): a wall point inside the tongue (tongue pushed against / past the wall) is a closure, gap 0.
    # The tongue region = its contour closed 4 cm below (the floor of the mouth / the root side).
    from polygon import contains_points
    poly = np.vstack([I, I[-1] + [0.0, -4.0], I[0] + [0.0, -4.0]])
    inside = contains_points(poly, O)
    d = np.where(inside, 0.0, d)
    mid = 0.5 * (O + I[j])
    seg = np.r_[np.hypot(*np.diff(mid, axis=0).T), STEP]
    # region: pharynx = points on the (near-vertical) posterior wall below the velum: x within 1.2 cm of the bottom x
    xb = O[-1, 0]
    phar = (np.abs(O[:, 0] - xb) < 1.2) & (O[:, 1] < A['incisor'][1] - 0.5)
    K = np.where(phar, PHAR[0], ORAL[0]); B = np.where(phar, PHAR[1], ORAL[1])
    a = K * np.maximum(d, 0.0) ** B
    # glottis end: cut the extension where the epilarynx tube starts (bottom `epi[0]` cm is the epilarynx)
    a = a[::-1]; seg = seg[::-1]; mid = mid[::-1]
    s = np.cumsum(seg)
    keep = s > epi[0]
    a = a[keep]; seg = seg[keep]
    if sing:
        h = np.cumsum(seg) <= HYPO_LEN
        a = np.where(h, a * (1 + HYPO_WIDEN * ws), a)
    ne = int(round(epi[0] / STEP))
    a = np.r_[np.full(ne, epi[1]), a]
    seg = np.r_[np.full(ne, epi[0] / ne), seg]
    nl = max(1, int(round((lip_th + lip_prot) / STEP)))
    a = np.r_[a, np.full(nl, LIPS[0] * max(lip_h, 0.0) ** LIPS[1])]
    seg = np.r_[seg, np.full(nl, (lip_th + lip_prot) / nl)]
    rl = float(os.environ.get('SPEAKER_RNDLAR', '0')) * float(lip_prot)
    if sing:
        # d100 (V2_LARDROP_F, cm): her own larynx lowering for singing (unknown: 0 .. the men's 0.8; a dart), along the voice
        # axis, applied as the same continuous stretch of the lower tube (not the wall's resampled bottom: d98)
        import sys as _s2
        _v2m = _s2.modules.get('v2'); t2_ = float(np.clip(getattr(_v2m, 'VOICE_T', 0.0), 0.0, 1.0)) if _v2m else 0.0
        rl += t2_ * float(os.environ.get('V2_LARDROP_F', '0'))
    if rl > 0:
        # d97 / d98 (SPEAKER_RNDLAR, cm per cm): rounding lowers the larynx with the lips' protrusion (the Dresden pair's
        # /u/ is 2.2 / 4.3 cm longer than their /a/: research/female_body_review_2026-12-06.md). The lower tube (epilarynx
        # and hypopharynx, the first 3 cm) is stretched by rl, continuously: d97 moved the wall's bottom instead, and the
        # wall's 0.25 cm resampling made the length jump by a cell as the lips moved (her "sing a": +0.38 cm in one frame)
        k = np.cumsum(seg) <= 3.0
        seg = np.where(k, seg * (1.0 + rl / max(float(seg[k].sum()), 1e-6)), seg)
    return np.maximum(a, floor), seg


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 5, figsize=(25, 5))
    for a_, s in zip(ax, range(1, 6)):
        A = anatomy(s); O = outer_wall(A)
        a_.plot(O[:, 0], O[:, 1], 'r.-', ms=2); a_.plot(*A['incisor'], 'ko')
        a_.set_aspect('equal'); a_.set_title('S%d (%d closure frames)' % (s, A['n_closure'])); a_.grid(lw=0.3)
    fig.savefig('/tmp/g_walls.png', dpi=60)
