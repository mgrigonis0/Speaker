"""d35: the same wobble measures on the NUS / GTS men's sung vowels (refs): detrended F0 sd and 90th-percentile 10 ms
step inside vowels >= 0.2 s (40 ms trimmed), and the F0 change over the last 40 ms before a following consonant.
python3 d35_wobble_men.py [sex M|F]"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs
sex = sys.argv[1] if len(sys.argv) > 1 else 'M'
V = ('aa', 'ae', 'ah', 'ao', 'eh', 'ih', 'iy', 'uw', 'ow', 'ey', 'ay', 'aw', 'uh')
sds, steps, falls, seen = [], [], [], set()
for v in V:
    n = 0
    for tok, k in refs.find_phones([v], mode='sung', sex=sex):
        ph = tok['phones']; a, b = ph[k][0], ph[k][1]
        if b - a < 0.2 or (tok['loc'], a) in seen: continue
        seen.add((tok['loc'], a))
        try: x, sr, t0 = refs.load(tok, pad=0.05)
        except Exception: continue
        P = parselmouth.Sound(x, sr).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
        t = P.xs() + t0; f = P.selected_array['frequency']
        s = (t > a + 0.04) & (t < b - 0.04) & (f > 0)
        if s.sum() < 8: continue
        c = 1200 * np.log2(f[s] / np.median(f[s])); tt = t[s]
        r = c - np.polyval(np.polyfit(tt, c, 1), tt); sds.append(r.std()); steps.append(np.abs(np.diff(c[::2])).max())
        if k + 1 < len(ph) and ph[k + 1][2] not in V:
            s2 = (t > b - 0.04) & (t < b) & (f > 0)
            if s2.sum() >= 4:
                cc = 1200 * np.log2(f[s2] / f[s2][0]); falls.append(cc[-1])
        n += 1
        if n >= 25: break
print('%s sung vowels n %d: detrended sd median %.1f c (90th %.1f), step90 %.1f c; fall before consonant median %.1f, 10th %.1f (n %d)' % (
    sex, len(sds), np.median(sds), np.percentile(sds, 90), np.percentile(steps, 90), np.median(falls), np.percentile(falls, 10), len(falls)))
