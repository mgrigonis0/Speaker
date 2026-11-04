"""M11 - articulator kinematics from the USC 75-speaker rtMRI (mid-sagittal, 83.28 fps, 2.4 mm pixels; Lim et al. 2021).

Method (declared): along a fixed image column per subject, the airway is the dark band under the palate; the tongue (or
lip / chin) surface is the first row, going down from the palate row, where the intensity crosses the half-way level
between the column's air (5th pct) and tissue (95th pct) values, with linear sub-pixel interpolation. Gap = surface row -
palate row (pixels x 0.24 cm). Edge positions are smoothed with a 3-frame (36 ms) moving mean before differentiating
(central difference): peak speeds are therefore lower bounds. Columns are hand-placed per subject on the mean image
(measurement convention, not a model number): see COLS.
Tokens: vcv1 order (Stimuli.pptx) aapaa oopoo eepee aataa ootoo eetee aakaa ookoo eekee aabaa ooboo eebee aadaa oodoo
eedee aagaa oogoo eegee; each token = a gap minimum between two vowel maxima at the oral column, found as the 18 deepest
minima at least 0.6 s apart.
Usage: python3 m11_rtmri_kinematics.py -> ../renders/m11_rtmri_kinematics.json
"""
import os, sys, json, glob, subprocess
import numpy as np

DATA = '/home/claude/data/usc75'
REN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders')
FPS = 65040 / 781
PX = 0.24
VCV1 = ['aapaa', 'oopoo', 'eepee', 'aataa', 'ootoo', 'eetee', 'aakaa', 'ookoo', 'eekee', 'aabaa', 'ooboo', 'eebee',
        'aadaa', 'oodoo', 'eedee', 'aagaa', 'oogoo', 'eegee']
# per subject: {name: (column x, row range y0..y1 searched downward, polarity 'air_above' = surface below a dark band)}
COLS = {}


def frames(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 84, 84).astype(float)


def edge(F, x, y0, y1, mode):
    """mode 'down_air_to_tissue': first air->tissue crossing going down from y0 (tongue surface under the palate);
    'down_tissue_to_air': first tissue->air crossing going down (bottom of chin / lower lip)."""
    col = F[:, y0:y1, max(x - 0, 0):x + 1].mean(2)
    lo, hi = np.percentile(col, 5), np.percentile(col, 95); th = 0.5 * (lo + hi)
    out = np.full(len(F), np.nan)
    for i, c in enumerate(col):
        s = c > th if mode == 'down_air_to_tissue' else c < th
        if mode == 'down_air_to_tissue':
            # start inside the air band: first row below y0 that is air
            a = np.nonzero(c < th)[0]
            if not len(a):
                out[i] = 0.0; continue
            j0 = a[0]; k = np.nonzero(c[j0:] > th)[0]
            if not len(k):
                continue
            j = j0 + k[0]
        else:
            k = np.nonzero(c < th)[0]
            if not len(k):
                continue
            j = k[0]
        if j == 0:
            out[i] = 0.0; continue
        f = (th - c[j - 1]) / (c[j] - c[j - 1] + 1e-9)
        out[i] = (j - 1 + np.clip(f, 0, 1))
    return out


def smooth(y, n=3):
    m = np.isfinite(y); z = np.interp(np.arange(len(y)), np.nonzero(m)[0], y[m])
    return np.convolve(z, np.ones(n) / n, mode='same')


COLS = {'sub009': {'mid': (38, 26, 46), 'back': (46, 26, 48), 'lips': (26, 33, 50)},
        'sub004': {'mid': (40, 27, 48), 'back': (48, 29, 50), 'lips': (22, 33, 50)},
        'sub006': {'mid': (36, 16, 40), 'back': (44, 17, 40), 'lips': (17, 27, 44)}}
GLITCH = 0.5      # cm per frame (60 cm/s in 12 ms): a tracking jump, masked (measurement convention)


def movements(e):
    from scipy.signal import find_peaks
    d = np.abs(np.diff(e)); bad = np.r_[False, d > GLITCH] | np.r_[d > GLITCH, False]
    e = e.copy(); e[bad] = np.nan; s = smooth(e, 3); v = np.gradient(s) * FPS
    ext = np.sort(np.r_[find_peaks(s, prominence=0.4)[0], find_peaks(-s, prominence=0.4)[0]])
    mv = []
    for a, b in zip(ext[:-1], ext[1:]):
        amp = s[b] - s[a]
        if abs(amp) < 0.5:
            continue
        seg = s[a:b + 1]
        i10 = np.nonzero(np.abs(seg - s[a]) >= 0.1 * abs(amp))[0][0]; i90 = np.nonzero(np.abs(seg - s[a]) >= 0.9 * abs(amp))[0][0]
        mv.append(dict(amp=float(amp), t1090=float((i90 - i10) / FPS), vpk=float(np.abs(v[a:b + 1]).max()),
                       gap_lo=float(min(s[a], s[b])), gap_hi=float(max(s[a], s[b]))))
    return mv


def pct(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return [round(float(np.percentile(v, q)), 3) for q in (25, 50, 75)] + [round(float(v.max()), 3)] if len(v) else None


def main():
    out = {}
    for s, cols in COLS.items():
        allmv = {}
        for lst in ('vcv1', 'vcv2', 'vcv3'):
            f = glob.glob(os.path.join(DATA, s, '2drt', 'video', '*_%s_r1_video.mp4' % lst))
            if not f:
                continue
            F = frames(f[0])
            for name, (x, y0, y1) in cols.items():
                allmv.setdefault(name, []).extend(movements(edge(F, x, y0, y1, 'down_air_to_tissue') * PX))
        out[s] = {n: dict(n=len(m), amp_cm=pct([abs(q['amp']) for q in m]), t1090_s=pct([q['t1090'] for q in m]),
                          vpeak_cms=pct([q['vpk'] for q in m]), gap_open_cm=pct([q['gap_hi'] for q in m]))
                  for n, m in allmv.items()}
        for n, r in out[s].items():
            print(s, n, r)
    json.dump(dict(subjects=out, note='M11 rtMRI kinematics; quartiles [p25, p50, p75, max]; see docstring'),
              open(os.path.join(REN, 'm11_rtmri_kinematics.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
