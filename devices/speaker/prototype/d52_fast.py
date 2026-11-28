"""d52: the fast part of the pitch (above 12 Hz: vibrato at 5-6 Hz excluded). Praat cc pitch, 5 ms; continuous voiced
runs >= 120 ms; 4th-order Butterworth high-pass at 12 Hz (zero-phase); rms in cents, in vowel middles and around voiced
consonants (+-30 ms), plus the largest 15 ms swing near each voiced consonant.  python3 d52_fast.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
from scipy.signal import butter, sosfiltfilt
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); VC = set('m n ng v z dh d b g l w r y'.split())
sos = butter(4, 12, 'hp', fs=200, output='sos')
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        try:
            x, sr = u['load'](); p = parselmouth.Sound(np.asarray(x, float) / (np.abs(x).max() + 1e-9), sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=600)
        except Exception: continue
        ts = np.array(p.xs()); f = p.selected_array['frequency']; hp = np.full(len(f), np.nan)
        v = f > 0; i = 0
        while i < len(f):
            if not v[i]: i += 1; continue
            j = i
            while j < len(f) and v[j]: j += 1
            if j - i >= 24:
                c = 1200 * np.log2(f[i:j] / 55); hp[i:j] = sosfiltfilt(sos, c)
                hp[i:i + 4] = np.nan; hp[j - 4:j] = np.nan  # edge transients
            i = j
        for a, b, ph in u['phones']:
            if ph in V and b - a >= 0.15: w = (ts >= a + 0.25 * (b - a)) & (ts <= b - 0.25 * (b - a)); kind = 'vowel'
            elif ph in VC: w = (ts >= a - 0.03) & (ts <= b + 0.03); kind = 'vcons'
            else: continue
            h = hp[w]; h = h[np.isfinite(h)]
            if len(h) < 4: continue
            R.append(dict(src=src, kind=kind, ph=ph, utt=u['id'].split('/')[-1], rms=float(np.sqrt(np.mean(h ** 2))), pk=float(h.max() - h.min())))
d = pd.DataFrame(R)
g = d.groupby(['src', 'kind'])
print(pd.DataFrame(dict(n=g.size(), rms_med=g.rms.median(), rms_p90=g.rms.quantile(0.9), swing_med=g.pk.median(), swing_p90=g.pk.quantile(0.9))).round(1).to_string())
o = d[d.src.str.startswith('ours')]
if len(o): print(o.groupby(['utt', 'kind']).pk.median().unstack().round(0).to_string())
