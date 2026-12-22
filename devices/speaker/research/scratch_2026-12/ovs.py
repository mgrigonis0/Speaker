import sys, os; sys.path.insert(0, '.'); import cfg, voice, score as SC, v2, numpy as np, pyworld as pw
from scipy.signal import resample_poly
cap = {}
_e = SC.ear
def ec(go, cmd, fv, *a, **k):
    cap['fv'] = np.array(fv); return _e(go, cmd, fv, *a, **k)
SC.ear = ec
y, sr, a, M = voice.sing('ah ah', [(48, 0.8), (52, 0.8)])
fv = cap['fv']; cps = v2.CPS; t = np.arange(len(fv)) / cps; c = 1200 * np.log2(fv / 440.0)
y24 = resample_poly(np.asarray(y, float), 24000, sr); f0, tt = pw.harvest(y24, 24000, f0_floor=60, f0_ceil=500, frame_period=5)
cr = np.where(f0 > 0, 1200 * np.log2(np.maximum(f0, 1) / 440.0), np.nan)
tgt = 1200 * np.log2(440 * 2 ** ((52 - 69) / 12) / 440)
k = (t > 0.8) & (t < 1.2); kr = (tt > 0.8) & (tt < 1.2)
print(os.environ.get('TAG'), 'commanded overshoot %.1f c, sung %.1f c; commanded dip before %.1f c, sung %.1f c' % (
    np.max(c[k]) - tgt, np.nanmax(cr[kr]) - tgt, (1200 * np.log2(440 * 2 ** ((48 - 69) / 12) / 440)) - np.min(c[(t > 0.6) & (t < 0.8)]),
    (1200 * np.log2(440 * 2 ** ((48 - 69) / 12) / 440)) - np.nanmin(cr[(tt > 0.6) & (tt < 0.8)])))
