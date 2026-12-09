"""lr7: how noisy her vowels are: WORLD aperiodicity (D4C, dB; 0 = all noise) per band in the vowels' middle half,
and the harmonics-to-noise share it implies; real women (VocalSet Row) vs ours.
    python3 -I noise.py TAG ..."""
import sys, json, glob, numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000
B = [(500, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 10000)]
def one(jf):
    d = json.load(open(jf)); ph = [q for p in d['phrases'] for q in p['ph']]
    y, sr = sf.read(d['take']['f']); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, FS, sr).astype(float)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0); ap = pw.d4c(y, f0, t, FS)
    fr = np.linspace(0, FS / 2, ap.shape[1]); rows = []
    for q in ph:
        if q[0] not in VOW: continue
        a, b = q[2] + (q[3] - q[2]) / 4, q[3] - (q[3] - q[2]) / 4
        for i in range(int(a / 0.005), int(b / 0.005)):
            if i < len(f0) and f0[i] > 0: rows.append([20 * np.log10(np.mean(ap[i, (fr >= lo) & (fr < hi)]) + 1e-9) for lo, hi in B])
    return np.median(np.array(rows), 0)
def show(lab, files):
    A = np.array([one(f) for f in files if json.load(open(f))['phrases']]); m = np.median(A, 0)
    print('%-8s' % lab, '  '.join('%d-%dk %5.1f' % (lo // 1000, hi // 1000, v) for (lo, hi), v in zip(B, m)), ' (%d)' % len(A))
show('real', sorted(glob.glob('/home/claude/data/d105/vs_female*_straight.json')))
for tag in sys.argv[1:]: show(tag, sorted(glob.glob('/home/claude/data/d108_%s/ours_female*.json' % tag)))
