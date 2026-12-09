"""lr6: two pitch bends of her start line vs the real women: (1) the highest pitch from the j of "gently" into its eh,
re the eh's median; (2) the highest pitch in the first 120 ms of "down"'s vowel, re that vowel's median (st).
Real women (VocalSet Row, 9): j 2.6 st (median; 0.3-14.4), down +0.2 st (0.0-0.4).
    python3 -I bends.py OURS.npy ..."""
import sys, pickle, numpy as np, pyworld as pw
from scipy.signal import resample_poly
for fn in sys.argv[1:]:
    y = resample_poly(np.load(fn), 24000, 44100); M = pickle.load(open(fn + '.M.pkl', 'rb')); st = M['stops']
    f0, t = pw.harvest(y, 24000, f0_floor=80, f0_ceil=1000, frame_period=5.0)
    jd = st[1]; ev = [e for e in M['ev'] if e[1] == 'N' and e[2] > jd[2]][0]          # eh: the j's end .. the n
    zh = [e for e in M['ev'] if e[1] == 'ZH'][0]
    eh = (t >= zh[3]) & (t < ev[2]) & (f0 > 0); w = (t >= jd[1] - 0.05) & (t < zh[3] + 0.05) & (f0 > 0)
    j = 12 * np.log2(f0[w].max() / np.median(f0[eh]))
    d = st[3]; nn = [e for e in M['ev'] if e[1] == 'N' and e[2] > d[2]][0]
    v = (t >= d[2]) & (t < nn[2]) & (f0 > 0); a = v & (t < d[2] + 0.12)
    print('%-34s j %5.1f st   down onset %+5.1f st' % (fn.split('/')[-1], j, 12 * np.log2(f0[a].max() / np.median(f0[v]))))
