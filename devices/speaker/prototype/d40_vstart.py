"""d40: the pitch in a sung vowel's first 0-40 / 40-80 ms re its middle (70 %) median, cents (NUS men, vowels >= 0.3 s,
Praat cc 5 ms; frames unvoiced at the very start skipped). -> research/runs/d40/vstart_men.json"""
import os, glob, json, numpy as np, parselmouth
from scipy.io import wavfile
import atlas as AT
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); R = {'c0': [], 'c1': [], 'c2': []}
for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
    if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
    sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
    p = parselmouth.Sound(x / np.abs(x).max(), sr).to_pitch_cc(time_step=0.005, pitch_floor=70, pitch_ceiling=1100)
    ts = p.xs(); f = p.selected_array['frequency']
    for l in open(lab):
        a, b, ph = l.split(); a, b = float(a), float(b)
        if ph not in V or b - a < 0.3: continue
        mid = f[(ts >= a + 0.15 * (b - a)) & (ts <= b - 0.15 * (b - a))]; mid = mid[mid > 0]
        if len(mid) < 20: continue
        med = np.median(mid)
        for k, (u, v) in zip(('c0', 'c1', 'c2'), ((0, .04), (.04, .08), (.08, .12))):
            s = f[(ts >= a + u) & (ts < a + v)]; s = s[s > 0]
            if len(s) >= 3: R[k].append(1200 * np.log2(np.mean(s) / med))
Q = [5, 10, 25, 50, 75, 90, 95]
out = {k: np.percentile(v, Q).tolist() for k, v in R.items()}
json.dump(dict(Q=Q, **out, n={k: len(v) for k, v in R.items()}), open('../research/runs/d40/vstart_men.json', 'w'), indent=1)
for k in R: print(k, len(R[k]), ' '.join('%6.0f' % v for v in out[k]))
