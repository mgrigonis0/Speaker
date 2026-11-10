"""K0.2-K0.4 / M18 - edge-based rtMRI measures (replaces M17's invalid line "air runs"), with a QA sheet per man.

Data: USC 75-speaker rtMRI (Lim et al. 2021, figshare 13725546), 2D midsagittal, 83.28 fps, 84 x 84 px of 2.4 mm, audio.
Read speech, supine (declared bias, Traser et al. 2014). Men listed in `research/notes/stage-k-data-2026-11-04.md`.

Why M17's lines failed: they counted every dark pixel on a line as air; bone (mandible cortex) and teeth are dark in this
MRI too, and the lip line sat partly in front of the face. M18 measures only **air bounded by soft tissue on both sides**
(a dark run with a tissue -> air edge at one end and air -> tissue at the other, both inside the line), found with
sub-pixel edges, and picks the run nearest a reference point. Air that touches the end of a line (outside the face) is
never counted.

Measurement conventions (none is a model number; all are declared here and in the research note):
  * Images: spatial Gaussian sigma 0.7 px (noise), profiles sampled every 0.25 px (bilinear).
  * **Aperture = intensity deficit** (partial-volume width): along a line, from the darkest point within TOL px of the
    line's reference, go out each way to the soft-tissue peak (max within W px); tissue level T(x) = straight line between
    the two peaks, air level A = the file's 1st percentile over all aperture lines (MRI noise floor in air);
    aperture = sum of clip((T - I) / (T - A), 0, 1) x step x 2.4 mm. A blurred slit keeps its intensity integral, so this
    stays linear below one pixel (2.4 mm), where a threshold run cannot see a gap. Dark bone or teeth between the two
    tissue peaks would count as air: lines are placed to avoid them and checked on the QA sheet.
  * Place aperture = minimum over a fan of parallel lines (the narrowest section of the place).
  * Kept for comparison (`*_thr`): M18 first version, bounded threshold run (half-way between the line's p5 / p95).
  * Lines are drawn once on sub004 (template) and mapped to each man by M17's registration (vcv1 mean image, similarity
    + vertical stretch); other lists of the same man are first registered to that man's vcv1 mean by translation
    (NCC, +-5 px, parabolic sub-pixel).
  * Jaw height: the chin's underside (last tissue -> air edge going down) on a fan of vertical lines, median, mm (+ = up).
    Rotation about the condyle moves chin and lower incisors by nearly the same amount (both ~34-35 px in front of it on
    sub004): declared approximation.
  * Larynx, velum body: M17's patch tracker (rigid NCC, +-6 px, sub-pixel), velum patch now velum-only (no palate).
Usage (prototype/):
  python3 m18_rtmri_edges.py qa sub004              -> QA sheet (scratch/fig) for one man
  python3 m18_rtmri_edges.py run [sub...]           -> ../renders/m18_rtmri_edges.json
"""
import os, sys, json, glob, subprocess
import numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m11_rtmri_kinematics import frames, VCV1
import m17_rtmri_body as M17

DATA = '/home/claude/data/usc75'
PX = 2.4; FPS = 65040 / 781; STEP = 0.25; TOL = 4.0
REG = M17.REG
VCV2 = ['aathaa', 'oothoo', 'eethee', 'aasaa', 'oosoo', 'eesee', 'aashaa', 'ooshoo', 'eeshee', 'aamaa', 'oomoo', 'eemee',
        'aanaa', 'oonoo', 'eenee', 'aalaa', 'ooloo', 'eelee']
BVT = ['beat', 'bit', 'bait', 'bet', 'bat', 'pot', 'but', 'bought', 'boat', 'boot', 'put', 'bite', 'butte', 'bird', 'Boyd',
       'abbot']
LISTS = {'01_vcv1': VCV1, '02_vcv2': VCV2, '04_bvt': BVT}

# Lines on sub004, (row, col) points. Fans: list of (p0, p1, ref) with ref = (row, col) of the expected air run.
def vfan(cols, r0, r1, rref):
    return [((r0, c), (r1, c), (rref, c)) for c in cols]


def hfan(rows, c0, c1, cref):
    return [((r, c0), (r, c1), (r, cref)) for r in rows]


LINES = dict(
    # placed on sub004's gridded frames (aapaa V1, aakaa closure; scratch QA 2026-11-05): upper lip cols 19-24 rows 20-30,
    # lower lip rows 38-46; palate mucosa rows 18-22; velum cols 54-60 rows 24-34; pharynx air cols 57-60.
    lips=vfan(range(18, 25), 20, 46, 33),          # upper lip -> lower lip (vertical), in the lips' column band
    front=vfan(range(26, 37), 18, 46, 29),         # palate / alveolar ridge -> tongue tip-blade, behind the incisors
    back=vfan(range(40, 55), 19, 46, 26),          # palate / velum -> tongue dorsum (velar place)
    port=hfan(range(22, 35), 48, 72, 59),          # velum back surface -> posterior pharyngeal wall (velopharyngeal port)
    phar=[hfan([r], 44, 72, 60) for r in (44, 50, 56)],   # pharynx width at three levels below the uvula (tongue root -> wall)
)
CHIN = list(range(19, 29)); CHIN_R = (46, 72)
PATCH = dict(larynx=((60, 52), (74, 64)), velum=((22, 52), (31, 60)), jaw=((48, 16), (62, 32)))


def tf(s, p, sh=(0.0, 0.0)):
    return M17.tf(s, p) + np.asarray(sh)


def prof(F, s, p0, p1, sh):
    a, b = tf(s, p0, sh), tf(s, p1, sh); n = int(np.ceil(np.linalg.norm(b - a) / STEP)) + 1; t = np.linspace(0, 1, n)
    pts = a[None] * (1 - t[:, None]) + b[None] * t[:, None]
    v = np.stack([nd.map_coordinates(f, pts.T, order=1) for f in F]); return v, pts, np.linalg.norm(b - a) / (n - 1)


def bounded_runs(row, th):
    """Air runs (row < th) with tissue at both ends inside the line; sub-pixel ends (sample units)."""
    a = row < th; out = []; i = 0; n = len(row)
    while i < n:
        if a[i]:
            j = i
            while j < n and a[j]:
                j += 1
            if i > 0 and j < n:
                s0 = i - 1 + (row[i - 1] - th) / (row[i - 1] - row[i] + 1e-9)
                s1 = j - 1 + (row[j - 1] - th) / (row[j - 1] - row[j] + 1e-9)
                out.append((s0, s1))
            i = j
        else:
            i += 1
    return out


W = 8.0


def deficit_row(row, u, A, st):
    """Intensity-deficit aperture (px) of one profile around index u; returns (aperture_px, iL, iR, imin)."""
    n = len(row); t = int(round(TOL / st)); w = int(round(W / st))
    lo, hi = max(0, u - t), min(n, u + t + 1); m = lo + int(np.argmin(row[lo:hi]))
    iL = max(0, m - w) + int(np.argmax(row[max(0, m - w):m + 1])); iR = m + int(np.argmax(row[m:min(n, m + w + 1)]))
    if iR - iL < 2:
        return 0.0, iL, iR, m
    x = np.arange(iL, iR + 1); T = row[iL] + (row[iR] - row[iL]) * (x - iL) / (iR - iL)
    d = np.clip((T - row[iL:iR + 1]) / np.maximum(T - A, 1e-6), 0, 1)
    return float(d.sum() * st), iL, iR, m


def aperture_def(F, s, fan, sh, A):
    best = np.full(len(F), np.inf); where = np.full(len(F), -1)
    for k, (p0, p1, ref) in enumerate(fan):
        v, pts, st = prof(F, s, p0, p1, sh)
        r = tf(s, ref, sh); u = int(np.argmin(np.linalg.norm(pts - r[None], axis=1)))
        for i, row in enumerate(v):
            a = deficit_row(row, u, A, st)[0] * PX
            if a < best[i]:
                best[i] = a; where[i] = k
    return best, where


def air_level(F, s, sh):
    v = np.concatenate([prof(F[::10], s, p0, p1, sh)[0].ravel() for k in ('lips', 'front', 'back', 'port')
                        for p0, p1, _ in LINES[k]]); return float(np.percentile(v, 1))


def aperture(F, s, fan, sh):
    """Per frame, per line: the bounded air run nearest the reference (within TOL px) -> its length (mm); else, if the
    profile at the reference is tissue -> 0 (contact); else (unbounded air at the reference: the line misses the
    structure, e.g. in front of the face) -> no value. Place aperture = min over the lines with a value (NaN if none)."""
    best = np.full(len(F), np.inf); where = np.full(len(F), -1)
    for k, (p0, p1, ref) in enumerate(fan):
        v, pts, st = prof(F, s, p0, p1, sh)
        th = 0.5 * (np.percentile(v, 5) + np.percentile(v, 95))
        r = tf(s, ref, sh); u = np.argmin(np.linalg.norm(pts - r[None], axis=1))
        for i, row in enumerate(v):
            runs = bounded_runs(row, th)
            near = [(min(abs(u - a), abs(u - b)) if not (a <= u <= b) else 0.0, a, b) for a, b in runs]
            near = [x for x in near if x[0] * st <= TOL]
            if near:
                d, a, b = min(near); val = (b - a) * st * PX
            elif row[u] >= th:
                val = 0.0
            else:
                continue
            if val < best[i]:
                best[i] = val; where[i] = k
    best[~np.isfinite(best)] = np.nan
    return best, where


def chin(F, s, sh):
    out = []
    for c in CHIN:
        v, pts, st = prof(F, s, (CHIN_R[0], c), (CHIN_R[1], c), sh)
        th = 0.5 * (np.percentile(v, 5) + np.percentile(v, 95)); e = np.full(len(F), np.nan)
        for i, row in enumerate(v):
            t = row > th; idx = np.nonzero(t[:-1] & ~t[1:])[0]
            if len(idx):
                j = idx[-1]; e[i] = j + (row[j] - th) / (row[j] - row[j + 1] + 1e-9)
        out.append(-(CHIN_R[0] + e * st) * PX)            # mm, + = up (rows grow downwards)
    return np.nanmedian(np.array(out), 0)


VEL_COLS = list(range(51, 58)); VEL_R = (44, 18); VEL_REF = 29   # vertical lines going UP through the velum (sub004)


def velum_low(F, s, sh, A):
    """Oral (lower) surface of the velum, mm (+ = up): on each vertical line going up, the tissue peak nearest VEL_REF
    (within TOL) and the darkest point below it (within W); the edge = the half-way crossing between them (sub-pixel).
    Valid only where oral air lies under the velum (open vowels, labial / alveolar holds); median over the lines."""
    out = []
    for c in VEL_COLS:
        v, pts, st = prof(F, s, (VEL_R[0], c), (VEL_R[1], c), sh)
        r = tf(s, (VEL_REF, c), sh); u = int(np.argmin(np.linalg.norm(pts - r[None], axis=1)))
        t = int(round(TOL / st)); w = int(round(W / st)); e = np.full(len(F), np.nan)
        for i, row in enumerate(v):
            lo, hi = max(1, u - t), min(len(row) - 1, u + t + 1); p = lo + int(np.argmax(row[lo:hi]))
            q0 = max(0, p - w); m = q0 + int(np.argmin(row[q0:p + 1]))          # below the peak = smaller index
            if p - m < 2 or row[m] > 0.5 * (row[p] + A):                          # no oral air under the velum
                continue
            h = 0.5 * (row[p] + row[m]); seg = row[m:p + 1]; j = int(np.nonzero(seg >= h)[0][0])
            if j == 0:
                continue
            x = m + j - 1 + (h - seg[j - 1]) / (seg[j] - seg[j - 1] + 1e-9)
            e[i] = VEL_R[0] - x * st          # edge height in the man's own pixels (line runs upward); differences only
        out.append(-np.asarray(e, float) * PX)
    with np.errstate(all='ignore'):
        return np.nanmedian(np.array(out), 0)


def patch(F, s, k, ref_i, sh):
    (r0, c0), (r1, c1) = PATCH[k]
    P = np.array([tf(s, p, sh) for p in [(r0, c0), (r0, c1), (r1, c0), (r1, c1)]])
    b = int(round(P[:, 0].min())), int(round(P[:, 0].max())), int(round(P[:, 1].min())), int(round(P[:, 1].max()))
    return M17.track(F, b, ref_i)                          # (dy, dx) mm, + = down / back


def shift_to(s, Fmean):
    """Translation of this file's mean image relative to the man's vcv1 r1 mean (px)."""
    ref = vcv1_mean(s)
    if ref is None:
        return (0.0, 0.0)
    A = (Fmean - Fmean.mean()) / Fmean.std(); B = (ref - ref.mean()) / ref.std(); C = np.full((11, 11), -2.0)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            C[dy + 5, dx + 5] = (np.roll(np.roll(B, dy, 0), dx, 1)[8:-8, 8:-8] * A[8:-8, 8:-8]).mean()
    i, j = np.unravel_index(np.argmax(C), C.shape)
    p = lambda m, z, q: 0.0 if abs(m - 2 * z + q) < 1e-9 else 0.5 * (m - q) / (m - 2 * z + q)
    dy = i - 5 + (p(C[i - 1, j], C[i, j], C[i + 1, j]) if 0 < i < 10 else 0)
    dx = j - 5 + (p(C[i, j - 1], C[i, j], C[i, j + 1]) if 0 < j < 10 else 0)
    return (float(dy), float(dx))


_MEAN = {}


def vcv1_mean(s):
    if s not in _MEAN:
        f = '%s/%s/2drt/video/%s_2drt_01_vcv1_r1_video.mp4' % (DATA, s, s)
        _MEAN[s] = nd.gaussian_filter(frames(f), (0, 0.7, 0.7)).mean(0) if os.path.exists(f) else None
    return _MEAN[s]


def segment(mp4, n, minlen=30):
    wav = '/tmp/m18_%d.wav' % os.getpid()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-ac', '1', wav], check=True)
    L, segs = utterances(wav, n, minlen); return L, segs


def utterances(wav, n, minlen=30):
    """M17's utterance finder, generalised to n utterances per file (minimum length minlen x 10 ms; bVt words: 10)."""
    from scipy.io import wavfile
    from scipy.signal import butter, sosfiltfilt
    sr, x = wavfile.read(wav); x = x.astype(float)
    y = sosfiltfilt(butter(4, [100, 1000], 'bandpass', fs=sr, output='sos'), x)
    k = int(0.05 * sr); e = np.convolve(y * y, np.ones(k) / k, 'same')[::int(0.01 * sr)]
    L = 10 * np.log10(e + 1.0); fl, pk = np.percentile(L, 20), np.percentile(L, 99); best = None
    for frac in np.arange(0.35, 0.86, 0.05):
        for gap in (15, 20, 25, 30):
            on = L > fl + frac * (pk - fl); segs = []; i = 0
            while i < len(on):
                if on[i]:
                    j = i
                    while j < len(on) and on[j]:
                        j += 1
                    segs.append([i, j]); i = j
                else:
                    i += 1
            m = []
            for g in segs:
                if m and g[0] - m[-1][1] < gap:
                    m[-1][1] = g[1]
                else:
                    m.append(g)
            m = [g for g in m if minlen < g[1] - g[0] < 200]
            if len(m) == n and (best is None or abs(frac - 0.6) < abs(best[0] - 0.6)):
                best = (frac, m)
    return L, (best[1] if best else [])


LAG_MAX = 0.6


def av_lag(F, s, sh, A, L):
    """Audio -> video offset d (s): an event at audio time t is in video frame (t + d) x FPS. Found by maximising the
    correlation of the audio level (100-1000 Hz, dB) with the summed lips + front + back aperture (all frames), over
    |d| <= LAG_MAX. NOT USED (2026-11-05): the whole-file correlation is ambiguous (utterances repeat every ~1.4 s; it
    gave -0.59 s for sub006 vcv1, where the closures themselves give -0.07 s). Kept as a record; use av_offset_tokens."""
    O = sum(aperture_def(F, s, LINES[k], sh, A)[0] for k in ('lips', 'front', 'back'))
    t = np.arange(len(F)) / FPS; tl = np.arange(len(L)) * 0.01; O = np.nan_to_num(O - np.nanmean(O))
    best = (-2.0, 0.0)
    for k in range(-int(LAG_MAX * FPS), int(LAG_MAX * FPS) + 1):
        d = k / FPS; la = np.interp(t - d, tl, L); ok = (t - d >= 0) & (t - d <= tl[-1])
        c = np.corrcoef(la[ok], O[ok])[0, 1]
        if c > best[0]:
            best = (float(c), d)
    return best[1], best[0]


PLACE = dict(p='lips', b='lips', m='lips', t='front', d='front', n='front', s='front', th='front', sh='front',
             l='front', k='back', g='back')


def place_of(w):
    c = w[2] if len(w) == 5 else w[2:4]
    return PLACE.get(c)


def av_offset_tokens(F, s, sh, A, L, segs, words, win=0.6):
    """Audio -> video offset from the closures themselves (VCV lists): for each token whose place is known and whose
    vowel is /a/ or /o/ (in /i/ the tongue apertures are near zero in the vowel too), the centre of the place's closed
    plateau in the video (3-frame smoothed aperture within min + 25 % of (window median - min), contiguous around the
    minimum, window +-win s around the audio closure centre), minus the audio closure centre. Returns the
    median offset (s), its IQR and the number of tokens. Event at audio time t -> video frame (t + d) x FPS."""
    ap = {k: nd.uniform_filter1d(np.nan_to_num(aperture_def(F, s, LINES[k], sh, A)[0], nan=99.0), 3)
          for k in ('lips', 'front', 'back')}
    d = []
    for w, sg in zip(words, segs):
        k = place_of(w)
        if k is None or w[0] not in 'ao':
            continue
        c0, c1, _, _ = M17.closure(L, sg); tc = 0.5 * (c0 + c1)
        i0, i1 = max(0, int((tc - win) * FPS)), min(len(F), int((tc + win) * FPS))
        if i1 - i0 < 10:
            continue
        a = ap[k][i0:i1]; m = int(np.argmin(a)); lev = a[m] + 0.25 * (np.median(a) - a[m]); j0 = j1 = m
        while j0 > 0 and a[j0 - 1] <= lev:
            j0 -= 1
        while j1 < len(a) - 1 and a[j1 + 1] <= lev:
            j1 += 1
        d.append((i0 + 0.5 * (j0 + j1)) / FPS - tc)          # centre of the closed plateau in the video
    if not d:
        return 0.0, [None, None], 0
    return float(np.median(d)), [float(np.percentile(d, 25)), float(np.percentile(d, 75))], len(d)


def token_times(L, sg, consonantal):
    """(vowel-before start, closure start, closure end) in s. bVt: the vowel = middle 40 % of the word ("closure" slot)."""
    if consonantal:
        c0, c1, v0, _ = M17.closure(L, sg); return v0, c0, c1
    a, b = sg; n = b - a; return a * 0.01, (a + 0.3 * n) * 0.01, (a + 0.7 * n) * 0.01


OFF_IQR = 0.06    # s: a file's closure offsets must agree this well, else its word assignment is unreliable -> skipped


def measure_file(s, mp4, words, consonantal=True, offset=None):
    L, segs = segment(mp4, len(words), 30 if consonantal else 10)
    if len(segs) != len(words):
        return None, 'utterances %d != %d' % (len(segs), len(words))
    Fall = nd.gaussian_filter(frames(mp4), (0, 0.7, 0.7)); sh = shift_to(s, Fall.mean(0))
    A = air_level(Fall, s, sh); off_info = None
    if offset is None:
        if not consonantal:
            return None, 'no offset from this man\'s VCV files'
        offset, iqr, n = av_offset_tokens(Fall, s, sh, A, L, segs, words); off_info = [offset, iqr, n]
        if iqr[0] is None or iqr[1] - iqr[0] > OFF_IQR:
            return None, 'unaligned: closure offsets IQR %s' % iqr
    d = offset
    # only the frames the tokens use are measured (vowel before + closure), for speed; series are indexed back below
    need = set()
    for w, sg in zip(words, segs):
        v0, c0, c1 = token_times(L, sg, consonantal)
        need.update(range(max(0, int((v0 + d) * FPS)), int((c1 + d) * FPS) + 2))
    idx = np.array(sorted(i for i in need if i < len(Fall))); F = Fall[idx]
    ap = {k: aperture_def(F, s, LINES[k], sh, A) for k in ('lips', 'front', 'back', 'port')}
    if os.environ.get('M18_THR'):                             # first-version threshold runs, comparison only
        ap.update({k + '_thr': aperture(F, s, LINES[k], sh) for k in ('lips', 'front', 'back', 'port')})
    ph = [aperture_def(F, s, fan, sh, A)[0] for fan in LINES['phar']]
    jaw = chin(F, s, sh); vel = velum_low(F, s, sh, A)
    pt = {k: patch(F, s, k, len(F) // 2, sh) for k in PATCH}
    def full(X):
        Y = np.full((len(Fall),) + np.shape(X)[1:], np.nan); Y[idx] = X; return Y
    ap ={k: (full(v), full(wh.astype(float))) for k, (v, wh) in ap.items()}; ph = [full(v) for v in ph]
    jaw, vel = full(jaw), full(vel); pt = {k: full(v) for k, v in pt.items()}; F = Fall
    rows = []
    for w, sg in zip(words, segs):
        a, b = sg
        if consonantal:
            c0, c1, v0, depth = M17.closure(L, sg)
        else:
            (v0, c0, c1), depth = token_times(L, sg, False), 0.0
        v0, c0, c1 = v0 + d, c0 + d, c1 + d                 # audio times -> video times (offset d)
        if v0 < 0:
            continue
        fv = np.arange(int(v0 * FPS), max(int(v0 * FPS) + 1, int((c0 - 0.05) * FPS)))
        fc = np.arange(int(c0 * FPS), max(int(c0 * FPS) + 1, int(c1 * FPS)))
        if fc[-1] >= len(F) or fv[-1] >= len(F):
            continue
        g = lambda X, ix: (float(np.nanmean(X[ix])) if np.isfinite(X[ix]).any() else None) if len(ix) else None
        e2, l2 = fc[:2], fc[-2:]
        r = dict(sub=s, w=w, t_close=[round(c0, 3), round(c1, 3)], dip_db=round(float(depth), 1), shift=sh, offset=d,
                 offset_info=off_info,
                 frames=[int(fv[0]), int(fv[-1]), int(fc[0]), int(fc[-1])])
        for k, (v, wh) in ap.items():
            r[k] = [g(v, fv), g(v, e2), g(v, l2), float(np.nanmin(v[fc])) if np.isfinite(v[fc]).any() else None]
        r['phar'] = [[g(v, fv), g(v, e2), g(v, l2)] for v in ph]
        r['jaw'] = [g(jaw, fv), g(jaw, e2), g(jaw, l2), float(np.nanmax(jaw[fc]))]
        r['velum_low'] = [g(vel, fv), g(vel, e2), g(vel, l2)]
        for k, v in pt.items():
            r['patch_' + k] = [[g(v[:, 0], fv), g(v[:, 0], e2), g(v[:, 0], l2)], [g(v[:, 1], fv), g(v[:, 1], e2), g(v[:, 1], l2)]]
        rows.append(r)
    return dict(rows=rows, series=dict(vel=vel, jaw=jaw, ap=ap, ph=ph, pt=pt, L=L, segs=segs, sh=sh)), None


def files(s):
    out = []
    for key, words in LISTS.items():
        for rep in ('r1', 'r2'):
            f = '%s/%s/2drt/video/%s_2drt_%s_%s_video.mp4' % (DATA, s, s, key, rep)
            if os.path.exists(f):
                out.append((key, rep, f, words))
    return out


CACHE = os.environ.get('M18_CACHE', '/home/claude/data/m18_out')     # per-man results (survive a restart)


def run(subs):
    out, skipped = [], []
    os.makedirs(CACHE, exist_ok=True)
    for s in subs:
        cp = os.path.join(CACHE, s + '.json')
        if os.path.exists(cp):
            c = json.load(open(cp)); out += c['tokens']; skipped += c['skipped']; continue
        offs = []; n0, k0 = len(out), len(skipped)
        for key, rep, f, words in files(s):
            try:
                cons = key != '04_bvt'
                o = None if cons else (float(np.median(offs)) if offs else None)
                res, err = measure_file(s, f, words, consonantal=cons, offset=o) if (cons or o is not None) else \
                    (None, "no offset from this man's VCV files")
                if res and cons:
                    offs.append(res['rows'][0]['offset'])
            except Exception as ex:                      # report, never hide
                res, err = None, 'error %r' % ex
            if res is None:
                skipped.append('%s %s %s: %s' % (s, key, rep, err)); print('skip', s, key, rep, err, flush=True); continue
            out += [dict(x, list=key, rep=rep) for x in res['rows']]; print(s, key, rep, len(res['rows']), flush=True)
        json.dump(dict(tokens=out[n0:], skipped=skipped[k0:]), open(cp, 'w'))
    return out, skipped


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'run'
    subs = sys.argv[2:] or sorted(REG)
    if cmd == 'run':
        out, skipped = run(subs)
        p = os.environ.get('M18_OUT', os.path.join(HERE, '..', 'renders', 'm18_rtmri_edges.json'))
        json.dump(dict(conventions=__doc__.split('Measurement conventions')[1].split('Usage')[0].strip(),
                       skipped=skipped, tokens=out), open(p, 'w'))
        print('tokens', len(out), 'skipped', len(skipped))
