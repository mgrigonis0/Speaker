"""d40: the NUS-48E men's sung vowel formants (Burg, F1-F3, max 5 kHz), per phone: monophthongs at 30-70 % of the label
(median), diphthongs at 30 % and 85 % (5-point medians around each), labels >= 0.15 s. -> research/runs/d40/vtargets_men.json"""
import os, glob, json, numpy as np, parselmouth
from scipy.io import wavfile
import atlas as AT
MONO = 'aa ae ah ao eh er ih iy uh uw'.split(); DIPH = 'ay aw ey ow oy'.split()
R = {}
for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
    if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
    sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
    x = x.mean(1) if x.ndim > 1 else x
    fm = parselmouth.Sound(x / np.abs(x).max(), sr).to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
    for l in open(lab):
        a, b, p = l.split(); a, b = float(a), float(b)
        if b - a < 0.15 or p not in MONO + DIPH: continue
        def at(c, w):
            ts = np.linspace(a + (c - w) * (b - a), a + (c + w) * (b - a), 5)
            return [float(np.nanmedian([fm.get_value_at_time(i, t) for t in ts])) for i in (1, 2, 3)]
        if p in MONO: R.setdefault(p, []).append(at(0.5, 0.2))
        else: R.setdefault(p + '@30', []).append(at(0.30, 0.05)); R.setdefault(p + '@85', []).append(at(0.85, 0.05))
out = {k: dict(n=len(v), F=np.round(np.nanmedian(np.array(v), 0)).tolist()) for k, v in R.items()}
os.makedirs('../research/runs/d40', exist_ok=True); json.dump(out, open('../research/runs/d40/vtargets_men.json', 'w'), indent=1)
for k in sorted(out): print('%-7s n %4d  %s' % (k, out[k]['n'], out[k]['F']))
