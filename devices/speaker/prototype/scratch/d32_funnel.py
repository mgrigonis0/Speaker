import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, cfg, v2, lyrics as LY, score as SC
from scipy.signal import butter, sosfiltfilt
art = SC.build(LY.parse('we', [(50, 0.8)]), v2.CPS); A = np.asarray(art['areas'], float); L = np.asarray(art['lens'])
ev = [e for e in art['events'] if e[1].lower() == 'w'][0]; kf = int(0.5 * (ev[2] + ev[3]) * v2.CPS)
base = A[kf].copy(); n = len(base); dx = L[kf] / n
print('cells %d dx %.3f cm; last 14 cells:' % (n, dx), np.round(base[-14:], 2))
cps = v2.CPS; nf = int(0.6 * cps); N = int(nf / cps * v2.FS)
def run(a):
    y, ug, ag = v2.synth(np.repeat(a[None], nf, 0), np.full(nf, L[kf]), np.zeros(nf), np.ones(nf), np.full(nf, 130.0), v2.lung(N, 5.7))
    s = np.asarray(y, float)[int(0.3 * 44100):]; h = sosfiltfilt(butter(4, [100, 5000], 'bandpass', fs=44100, output='sos'), s)
    F = parselmouth.Sound(s, 44100).to_formant_burg(max_number_of_formants=5, maximum_formant=5000)
    f = [np.nanmedian([F.get_value_at_time(k, t) for t in np.arange(0.05, 0.25, 0.01)]) for k in (1, 2, 3)]
    return 10 * np.log10(np.mean(h ** 2) + 1e-20), f
lv0, f0 = run(base); print('uniform tube (plan): F %s' % np.round(f0).astype(int))
for nopen, wide in ((3, 0.6), (3, 1.0), (5, 0.6), (2, 0.6)):
    a = base.copy(); k = np.where(base[-14:] < 0.3)[0]; tube = 14 - k[0]           # the narrow lip tube cells
    a[-tube:-nopen] = wide
    lv, f = run(a); print('funnel: last %d cells (%.1f cm) at the lips %.2f, the %d before %.1f: level %+.1f dB, F %s' % (nopen, nopen * dx, base[-1], tube - nopen, wide, lv - lv0, np.round(f).astype(int)))
