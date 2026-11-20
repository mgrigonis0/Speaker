import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cfg, lyrics as LY, score as SC, v2, d27_bench as B
if os.environ.get("TR"): v2.TRACE = 1
from scipy.signal import butter, sosfiltfilt
word = sys.argv[1] if len(sys.argv) > 1 else 'home'
sy = LY.parse(word, B.notes_for(word)); art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS
f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
for m, d in art['notes']: f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
N = int(nf / cps * v2.FS); Pl = SC.breath(f0, cps, N)
y, ug, ag = v2.synth(np.asarray(art['aopen'], float), np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f0, Pl, teeth=art['teeth'])
y = np.asarray(y, float); ug = np.asarray(ug, float); ag = np.asarray(ag, float); sr = 44100
h = [e for e in art['events'] if e[1] == 'hh'][0]; print('h %.3f-%.3f' % (h[2], h[3]))
yb = sosfiltfilt(butter(4, [100, 5000], 'bandpass', fs=sr, output='sos'), y)
ru = len(ug) / (len(y) / sr)
L = lambda a, b: 10 * np.log10(np.mean(yb[int(a * sr):int(b * sr)] ** 2) + 1e-20)
ref = L(h[3] + 0.25, h[3] + 0.35)
for t0 in np.arange(h[2] - 0.04, h[3] + 0.08, 0.02):
    i0, i1 = int(t0 * ru), int((t0 + 0.02) * ru)
    print('%.3f addu %.2f  Pl %4.1f cmH2O  glottal area %.3f cm2  flow mean %5.0f swing %5.0f cm3/s  level %+6.1f dB re vowel' % (t0, np.asarray(art['addu'])[int(t0 * cps)], Pl[int(t0 * v2.FS)] / 980.0,
          ag[i0:i1].mean(), ug[i0:i1].mean(), ug[i0:i1].max() - ug[i0:i1].min(), L(t0, t0 + 0.02) - ref))
if os.environ.get('TR'):
    tr = np.asarray(v2.LAST_TRACE); rt = len(tr) / (len(y) / sr)
    for t0 in np.arange(h[2], h[3] + 0.04, 0.02):
        q = tr[int(t0 * rt):int((t0 + 0.02) * rt)]
        print('%.3f supraglottal: amin %.3f cm2  v %.0f cm/s  U/A %.0f  drop %.0f dyn/cm2 (%.2f cmH2O)' % (t0, q[:, 0].mean(), q[:, 1].mean(), q[:, 2].mean(), q[:, 4].mean(), q[:, 4].mean() / 980))
