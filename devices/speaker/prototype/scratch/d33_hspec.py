import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cfg, line_probe as LP, d27_bench as B, lyrics as LY, score as SC, v2
from scipy.signal import butter, sosfiltfilt, welch
y, fs, art = LP.render_ours('home', B.notes_for('home')); x = np.asarray(y, float); fs = int(fs)
h = [e for e in art['events'] if e[1] == 'hh'][0]; a, b = h[2] + 0.02, h[3]
xb = sosfiltfilt(butter(4, [100, 8000], 'bandpass', fs=fs, output='sos'), x)
L = lambda p, q: 10 * np.log10(np.mean(xb[int(p * fs):int(q * fs)] ** 2) + 1e-20)
f, P = welch(x[int(a * fs):int(b * fs)], fs, nperseg=1024); m = (f > 200) & (f < 8000)
bands = [(200, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]
print('%s h level %.1f dB re vowel, centroid %.0f Hz, bands %s' % (os.environ.get('TAG', ''), L(a, b) - L(h[3] + 0.25, h[3] + 0.35), (P[m] * f[m]).sum() / P[m].sum(),
      ' '.join('%d-%d:%.0f' % (lo, hi, 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-30)) for lo, hi in bands)))
