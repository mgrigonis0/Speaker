import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP
from scipy.signal import butter, sosfiltfilt, welch
for w in sys.argv[1].split(','):
    y, fs, art = LP.render_ours(w, [(50, 0.8)]); x = np.nan_to_num(np.asarray(y, float)); fs = int(fs)
    h = [e for e in art['events'] if e[1] == 'hh'][0]; a, b = h[2] + 0.01, h[3]
    xb = sosfiltfilt(butter(4, [100, 8000], 'bandpass', fs=fs, output='sos'), x)
    L = lambda p, q: 10 * np.log10(np.mean(xb[int(p * fs):int(q * fs)] ** 2) + 1e-20)
    f, P = welch(x[int(a * fs):int(b * fs)], fs, nperseg=512); m = (f > 200) & (f < 8000)
    bands = [(200, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]
    tot = P[m].sum()
    print('%-10s %-5s h %.1f dB re vowel, centroid %.0f, band shares %s' % (os.environ.get('TAG', ''), w, L(a, b) - L(h[3] + 0.2, h[3] + 0.3), (P[m] * f[m]).sum() / tot,
          ' '.join('%d-%d:%.0f%%' % (lo, hi, 100 * P[(f >= lo) & (f < hi)].sum() / tot) for lo, hi in bands)), flush=True)
