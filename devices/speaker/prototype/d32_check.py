"""d32: the w / uu checks on renders/d32 TAGs: "we" (w formants at the w's middle, level contour re the vowel from the
w's start), "sweet" (s centroid first / last 40 ms, level contour), "moon" (uu F1-F3 at its middle), the plan's narrowest
cell 2-4 cm behind the lips during each w. python3 d32_check.py TAG [TAG ...]"""
import os, sys
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lyrics as LY, score as SC, v2, lines as LN, d27_bench as B, d30_lvl as DL, d28_sround as SR
def ev_of(T, N): return SC.build(LY.parse(T, N), v2.CPS)['events']
def fm(x, sr, t, k=(1, 2, 3)):
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    return [np.nanmedian([F.get_value_at_time(q, u) for u in np.arange(t - 0.01, t + 0.0101, 0.002)]) for q in k]
for tag in sys.argv[1:]:
    rd = lambda n: wavfile.read(os.path.join(HERE, '..', 'renders', 'd32', '%s_%s.wav' % (n, tag)))
    sr, x = rd('we'); x = x.astype(float); e = [q for q in ev_of('we', [(50, 0.8)]) if q[1].lower() == 'w'][0]
    c = DL.contour(x, sr, e[2], e[3] + 0.1, e[3] + 0.5)
    print('%-5s we: w F %s | level from w start (0 20 40 60 80 ms) %s' % (tag, np.round(fm(x, sr, 0.5 * (e[2] + e[3]))).astype(int), ' '.join('%+.1f' % v for v in c[6:15:2])))
    sr, x = rd('sweet'); x = x.astype(float); r = SR.meas(x, sr, 0.278, 0.455); c = DL.contour(x, sr, 0.455, 0.65, 1.2)
    print('      sweet: s %d -> %d Hz | level %s' % (r['c_first'], r['c_last'], ' '.join('%+.1f' % v for v in c[6:15:2])))
    if not os.path.exists(os.path.join(HERE, '..', 'renders', 'd32', 'moon_%s.wav' % tag)): continue
    sr, x = rd('moon'); x = x.astype(float); ev = ev_of(*LN.LINES['moon']); m = [q for q in ev if q[1].lower() == 'm']
    m2 = [q for q in ev if q[1].lower() == 'n']; t = 0.5 * (m[1][3] + m2[1][2]) if len(m) > 1 and len(m2) > 1 else None
    if t: print('      moon: uu F %s (at %.2f)' % (np.round(fm(x, sr, t)).astype(int), t))
print('men: we (word-initial w, sung) level ~ -3 dB through the w; sung s+w level -25.9 -1.8 +0.3 0.0; s 5472 -> 4284;')
print('     w F 333 / 800 / 2264 (before iy F2 ~1000); sung uw (VocalSet/low-F0 target) 306 / 1261 / 2263')
