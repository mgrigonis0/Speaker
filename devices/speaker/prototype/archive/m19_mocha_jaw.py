"""K0.2 / M19 - jaw from EMA: MOCHA-TIMIT msak0 (one man, 460 read sentences, Carstens AG100, 500 Hz; Wrench 1999,
QMUC; licence: research / educational / individual use, not commercial without permission -> statistics only, the data
never ship and stay out of git). Data: /home/claude/data/mocha (user-supplied archive msak0_v1_1, 2026-11-05).

Coordinates (checked on the data, not from a manual): coils relative to the upper-incisor coil (ui ~ 0 +- 0.7 mm in every
file: head-corrected), units 0.01 mm (bridge of nose 58-60 mm above ui, velum coil 56-60 mm behind it: anatomical),
x + = backwards, y + = up. Coils: li lower incisor (= jaw), ul / ll lips, tt tongue tip, tb blade, td dorsum, v velum.
Speech of a speaker of English, read, upright (no supine bias, unlike the MRI). Phone labels: MOCHA v1.1 (~6 %
transcription errors stated by the authors).

Measurement conventions (none is a model number):
  * Positions low-passed at 20 Hz (4th-order Butterworth, zero phase): EMA kinematics are band-limited well below that.
  * Jaw height = li_y; jaw opening of a vowel = (speaker's high jaw = p99 of li_y over speech frames) - li_y at the
    vowel's midpoint, vowels >= 50 ms.
  * Closing gesture V -> C: from the previous vowel's midpoint to the consonant's target inside its label (lips: min
    vertical aperture ul_y - ll_y for p b m; tip: max tt_y for t d n s z l; dorsum: max td_y for k g ng).
    Jaw share = jaw rise / articulator rise (lips: aperture closed), gestures with an articulator change >= 3 mm.
    The tongue and lower lip ride on the jaw, so the share is the part of the closing the jaw did.
  * Kinematics into the closure: 10-90 % time of the articulator rise, peak speed (central difference, cm/s), for the
    jaw and the articulator (cross-check of M11's rtMRI 96 ms / 23 cm/s).
  * Vowel classes (declared grouping): open a aa o oo ai ow; mid e ei @ @@ ou uh oi; close ii i iy uu u.
Usage (prototype/): python3 m19_mocha_jaw.py -> ../renders/m19_mocha_jaw.json
"""
import os, sys, glob, json
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('MOCHA', '/home/claude/data/mocha')
FS = 500.0
BAD_TT = {'msak0_118'}                                     # README: tongue-tip coil corrupted
VOW = dict(open='a aa o oo ai ow'.split(), mid='e ei @ @@ ou uh oi'.split(), close='ii i iy uu u'.split())
V_ALL = sum(VOW.values(), [])
PLACE = dict(lips=('p', 'b', 'm'), tip=('t', 'd', 'n', 's', 'z', 'l'), dorsum=('k', 'g', 'ng'))
SOS = butter(4, 20, fs=FS, output='sos')


def ema(f):
    b = open(f, 'rb').read(); k = b.index(b'EST_Header_End\n'); h = b[:k].decode('latin1')
    n = int([l for l in h.split('\n') if l.startswith('NumFrames')][0].split()[1])
    a = np.frombuffer(b[k + 15:k + 15 + n * 22 * 4], '<f4').reshape(n, 22).astype(float)
    names = ['ui', 'li', 'ul', 'll', 'tt', 'tb', 'td', 'v', 'xx', 'bn']; d = {}
    for i, c in enumerate(names[:5]):
        d[c] = a[:, [2 + i, 7 + i]] / 100.0                 # mm
    for i, c in enumerate(names[5:]):
        d[c] = a[:, [12 + i, 17 + i]] / 100.0
    for c in d:
        if len(a) > 30:
            d[c] = sosfiltfilt(SOS, d[c], axis=0)
    return a[:, 0], d


def labels(f):
    out = []
    for l in open(f):
        p = l.split()
        if len(p) == 3:
            out.append((float(p[0]), float(p[1]), p[2]))
    return out


def q(v):
    v = [x for x in v if np.isfinite(x)]
    return [round(float(np.percentile(v, p)), 2) for p in (10, 25, 50, 75, 90)] + [len(v)] if v else [None] * 5 + [0]


def rise(x, t):
    """10-90 % time (s) and peak speed (cm/s) of a monotone-ish rise x(t) (mm)."""
    a, b = x[0], x[-1]; s = np.sign(b - a) or 1.0; y = (x - a) * s; A = abs(b - a)
    if A <= 0:
        return np.nan, np.nan
    i10 = np.argmax(y >= 0.1 * A); i90 = np.argmax(y >= 0.9 * A)
    v = np.gradient(y, t) / 10.0
    return float(t[i90] - t[i10]), float(np.max(v))


def main():
    files = sorted(glob.glob(os.path.join(DATA, 'msak0_*.ema'))); res = {}
    jawv = {v: [] for v in V_ALL}; G = []
    allspeech = []
    for f in files:
        base = os.path.basename(f)[:-4]; lab = labels(f[:-4] + '.lab'); t, d = ema(f)
        for a, b, p in lab:
            if p not in ('sil', 'breath'):
                allspeech.append(d['li'][(t >= a) & (t < b), 1])
    hi = float(np.percentile(np.concatenate(allspeech), 99))
    for f in files:
        base = os.path.basename(f)[:-4]; lab = labels(f[:-4] + '.lab'); t, d = ema(f)
        at = lambda a: int(np.clip(round(a * FS), 0, len(t) - 1))
        jaw = d['li'][:, 1]; ap = d['ul'][:, 1] - d['ll'][:, 1]
        for i, (a, b, p) in enumerate(lab):
            if p in V_ALL and b - a >= 0.05:
                jawv[p].append(hi - jaw[at(0.5 * (a + b))])
            if i == 0:
                continue
            pa, pb, pv = lab[i - 1]
            if pv not in V_ALL:
                continue
            for place, cs in PLACE.items():
                if p not in cs or (place == 'tip' and base in BAD_TT):
                    continue
                i0, i1, j1 = at(0.5 * (pa + pb)), at(a), at(b)
                if j1 - i1 < 2:
                    continue
                if place == 'lips':
                    sig = -ap
                elif place == 'tip':
                    sig = d['tt'][:, 1]
                else:
                    sig = d['td'][:, 1]
                k = i1 + int(np.argmax(sig[i1:j1 + 1]))
                dA = sig[k] - sig[i0]; dJ = jaw[k] - jaw[i0]
                cls = [c for c, vs in VOW.items() if pv in vs][0]
                tr, vr = rise(sig[i0:k + 1], t[i0:k + 1]) if k - i0 > 3 else (np.nan, np.nan)
                tj, vj = rise(jaw[i0:k + 1], t[i0:k + 1]) if k - i0 > 3 else (np.nan, np.nan)
                G.append(dict(f=base, c=p, place=place, v=pv, cls=cls, d_art=float(dA), d_jaw=float(dJ),
                              share=float(dJ / dA) if dA >= 3 else np.nan, t1090=tr, vpeak=vr, jaw_vpeak=vj,
                              jaw_at_target=float(hi - jaw[k]), dur=float(k - i0) / FS))
    out = dict(source='MOCHA-TIMIT msak0 (Wrench 1999), 460 sentences, EMA 500 Hz', jaw_high_mm=round(hi, 2))
    out['jaw_opening_per_vowel_mm'] = {v: q(x) for v, x in jawv.items() if x}
    for place in PLACE:
        for cls in VOW:
            X = [g for g in G if g['place'] == place and g['cls'] == cls]
            out['share|%s|%s' % (place, cls)] = q([g['share'] for g in X])
            out['d_art_mm|%s|%s' % (place, cls)] = q([g['d_art'] for g in X])
            out['d_jaw_mm|%s|%s' % (place, cls)] = q([g['d_jaw'] for g in X])
        X = [g for g in G if g['place'] == place]
        out['t1090_s|%s' % place] = q([g['t1090'] for g in X if g['d_art'] >= 3])
        out['vpeak_cms|%s' % place] = q([g['vpeak'] for g in X if g['d_art'] >= 3])
        out['jaw_vpeak_cms|%s' % place] = q([g['jaw_vpeak'] for g in X if abs(g['d_jaw']) >= 1])
        out['jaw_opening_at_closure_mm|%s' % place] = q([g['jaw_at_target'] for g in X])
    for c in sum(PLACE.values(), ()):
        out['share_by_consonant|%s' % c] = q([g['share'] for g in G if g['c'] == c])
        out['jaw_opening_at_closure_by_consonant_mm|%s' % c] = q([g['jaw_at_target'] for g in G if g['c'] == c])
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm19_mocha_jaw.json'), 'w'), indent=0)
    for k, v in out.items():
        print('%-48s %s' % (k, v))


if __name__ == '__main__':
    main()
