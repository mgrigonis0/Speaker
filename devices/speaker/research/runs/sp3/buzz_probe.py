"""sp5: what makes the man's voice buzzy when his folds close more (V2_GEO_XRS_M 0.33, user 13:06 "33 gets buzzy")?
Held "saw" at G3, 0.6-1.25 s: least glottal area, closed share, ring band (2.2-3.5 kHz re 0.2-1 kHz), H1-H2, the noise
(WORLD aperiodicity, 0-3 kHz band), the flow's closing speed (the flow derivative's negative peak re its RMS), and
cycle-to-cycle level jumps (shimmer, dB)."""
import sys, os; sys.path.insert(0, '.')
import cfg, voice, score as SC, v2, numpy as np, pyworld as pw
from scipy.signal import resample_poly
cap = {}; _e = SC.ear
def ec(*a, **k):
    r = _e(*a, **k); cap['o'] = r[0]; return r
SC.ear = ec
y, sr, a, M = voice.sing('saw', [(55, 1.6)])
o = cap['o']; FS = v2.FS; ag = np.asarray(o[2], float)[int(0.6 * FS):int(1.25 * FS)]; ug = np.asarray(o[1], float)[int(0.6 * FS):int(1.25 * FS)]
yy = np.asarray(o[0], float)[int(0.6 * sr):int(1.25 * sr)]
X = np.abs(np.fft.rfft(yy * np.hanning(len(yy)))) ** 2; f = np.fft.rfftfreq(len(yy), 1 / sr)
b = lambda lo, hi: 10 * np.log10(X[(f >= lo) & (f < hi)].sum())
f0 = 196.0; h = lambda k: 10 * np.log10(X[(f > k * f0 - 15) & (f < k * f0 + 15)].max())
y24 = resample_poly(yy, 24000, sr); F0, t = pw.harvest(y24, 24000, f0_floor=80, f0_ceil=400, frame_period=5)
ap = pw.d4c(y24, F0, t, 24000); ba = pw.code_aperiodicity(ap, 24000)
du = np.diff(ug); per = int(FS / f0); pk = [du[i:i + per].min() for i in range(0, len(du) - per, per)]
amp = [yy[i:i + int(sr / f0)].std() for i in range(0, len(yy) - int(sr / f0), int(sr / f0))]
print(os.environ.get('TAG'), 'least %.4f closed %.2f ring %.1f H1-H2 %.1f noise %.1f closing %.1f shimmer %.2f dB' % (
    ag.min(), (ag < 0.002).mean(), b(2200, 3500) - b(200, 1000), h(1) - h(2), np.median(ba[:, 0]), -np.median(pk) / du.std(),
    np.mean(np.abs(np.diff(20 * np.log10(amp))))))
