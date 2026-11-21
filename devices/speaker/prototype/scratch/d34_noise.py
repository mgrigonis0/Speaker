import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, cfg, line_probe as LP, d27_bench as B
from scipy.signal import butter, sosfiltfilt, welch
tag = os.environ.get('TAG', '')
y, fs, art = LP.render_ours('home', B.notes_for('home')); x = np.asarray(y, float); fs = int(fs)
h = [e for e in art['events'] if e[1] == 'hh'][0]; a, b = h[2] + 0.02, h[3]
xb = sosfiltfilt(butter(4, [100, 8000], 'bandpass', fs=fs, output='sos'), x)
L = lambda p, q: 10 * np.log10(np.mean(xb[int(p * fs):int(q * fs)] ** 2) + 1e-20)
f, P = welch(x[int(a * fs):int(b * fs)], fs, nperseg=1024); m = (f > 200) & (f < 8000)
hl = L(a, b) - L(h[3] + 0.25, h[3] + 0.35); cen = (P[m] * f[m]).sum() / P[m].sum()
y, fs2, art = LP.render_ours('ma', [(55, 1.2)]); z = np.nan_to_num(np.asarray(y, float))
S = parselmouth.Sound(z[int(0.5 * fs):int(1.1 * fs)], fs)
hnr = parselmouth.praat.call(S.to_harmonicity_cc(minimum_pitch=90), 'Get mean', 0, 0)
y, fs2, art = LP.render_ours('ma', [(48, 1.2)]); z = np.nan_to_num(np.asarray(y, float))
hnr2 = parselmouth.praat.call(parselmouth.Sound(z[int(0.5 * fs):int(1.1 * fs)], fs).to_harmonicity_cc(minimum_pitch=60), 'Get mean', 0, 0)
print('%-14s h %.1f dB re vowel (men -10), centroid %.0f (men 1600-2100) | ma G3 HNR %.1f, C3 HNR %.1f (men ~24)' % (tag, hl, cen, hnr, hnr2), flush=True)
