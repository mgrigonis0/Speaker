"""d32: is a sonorant through narrow lips too quiet in the engine? The tract at the w of "we" (current env, e.g. set U),
held 0.6 s, with only the lip opening (the cells of the lip tube, from the end back to the first cell wider than 2x the
lip area) scaled to LIP cm^2. Prints level (0.1-5 kHz, dB re the 1.0 cm^2 case of the same run), DC flow, F1-F2.
python3 d32_lips.py [lip areas...]"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfg, v2, lyrics as LY, score as SC
from scipy.signal import butter, sosfiltfilt
art = SC.build(LY.parse('we', [(50, 0.8)]), v2.CPS); A = np.asarray(art['areas'], float); L = np.asarray(art['lens'])
ev = [e for e in art['events'] if e[1].lower() == 'w'][0]; kf = int(0.5 * (ev[2] + ev[3]) * v2.CPS)
base = A[kf].copy(); lip0 = base[-1]
n_t = 1
while n_t < len(base) - 1 and base[-1 - n_t] < 2.5 * lip0: n_t += 1
cps = v2.CPS; nf = int(0.6 * cps); N = int(nf / cps * v2.FS)
res = []
for la in [1.0] + [float(a) for a in sys.argv[1:]]:
    a = base.copy(); a[-n_t:] = a[-n_t:] * (la / lip0)
    Af = np.repeat(a[None], nf, 0)
    y, ug, ag = v2.synth(Af, np.full(nf, L[kf]), np.zeros(nf), np.ones(nf), np.full(nf, 130.0), v2.lung(N, 5.7))
    y = np.asarray(y, float); s = y[int(0.3 * 44100):]
    h = sosfiltfilt(butter(4, [100, 5000], 'bandpass', fs=44100, output='sos'), s)
    lvl = 10 * np.log10(np.mean(h ** 2) + 1e-20); dc = float(np.mean(np.asarray(ug)[N // 2:]))
    F = parselmouth.Sound(s, 44100).to_formant_burg(max_number_of_formants=5, maximum_formant=5000)
    f = [np.nanmedian([F.get_value_at_time(k, t) for t in np.arange(0.05, 0.25, 0.01)]) for k in (1, 2)]
    res.append((la, lvl, dc, f))
for la, lvl, dc, f in res:
    print('lip %.2f  level %+6.1f dB  DC flow %5.0f cm3/s  F1 %4.0f F2 %4.0f' % (la, lvl - res[0][1], dc, f[0], f[1]))
print('(lip tube cells scaled: %d, lip in plan %.2f)' % (n_t, lip0))
