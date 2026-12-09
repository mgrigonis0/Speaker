"""sp5: H1-H2 (dB, uncorrected) in vowels, the same way on the real singers (VocalSet Row, straight) and ours (a Row
bench), the vowels' middle half, per singer the median. A pressed voice has H1 well under H2; a breathy one over.
    python3 -I h1h2.py TAG..."""
import sys, json, glob
import numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())


def h1h2(wav, ph):
    y, sr = sf.read(wav); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, 24000, sr); sr = 24000
    f0, t = pw.harvest(y.astype(float), sr, f0_floor=60, f0_ceil=1000, frame_period=5); out = []
    for p in ph:
        if p[0] not in VOW or p[3] - p[2] < 0.12: continue
        a, b = p[2] + (p[3] - p[2]) / 4, p[3] - (p[3] - p[2]) / 4
        fv = f0[int(a / 0.005):int(b / 0.005)]; fv = fv[fv > 0]
        if len(fv) < 5: continue
        F = np.median(fv); seg = y[int(a * sr):int(b * sr)]; n = 1 << int(np.ceil(np.log2(len(seg) * 4)))
        X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n)); f = np.fft.rfftfreq(n, 1 / sr)
        pk = lambda k: 20 * np.log10(X[(f > k * F * 0.94) & (f < k * F * 1.06)].max() + 1e-12)
        out.append(pk(1) - pk(2))
    return float(np.median(out)) if out else np.nan


for tag in ['real'] + sys.argv[1:]:
    R = {'male': [], 'female': []}
    fs = sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')) if tag == 'real' else sorted(glob.glob('/home/claude/data/d108%s/ours_*.json' % tag))
    for jf in fs:
        d = json.load(open(jf))
        if not d['phrases']: continue
        s = d['take']['singer']; sex = 'female' if 'female' in s else 'male'
        R[sex].append(h1h2(d['take']['f'], [q for p in d['phrases'] for q in p['ph']]))
    print(tag, ' '.join('%s %.1f [%.1f %.1f] n%d' % (k, np.nanmedian(v), np.nanpercentile(v, 25), np.nanpercentile(v, 75), len(v)) for k, v in R.items() if v))
