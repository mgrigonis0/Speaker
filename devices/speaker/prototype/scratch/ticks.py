import sys, numpy as np
sys.path.insert(0,'.')
import human_bench as HB
from scipy.signal import butter, sosfiltfilt
def ticks(x, sr):
    h = sosfiltfilt(butter(4, 3000, 'high', fs=sr, output='sos'), x); w = int(0.001 * sr)
    e = 10 * np.log10(np.add.reduceat(h ** 2, np.arange(0, len(h) - w, w)) + 1e-9); top = np.percentile(e, 99)
    out = []
    for i in range(10, len(e) - 5):
        j = e[i] - np.median(e[i - 10:i])
        if j >= 15 and e[i] >= e[i + 1] and np.min(e[i + 1:i + 5]) < e[i] - 8 and e[i] > top - 25: out.append((i / 1000, j))
    return out, len(e) / 1000
for f in sys.argv[1:]:
    sr, x = HB.read_wav(f); x = np.asarray(x, float)
    if x.ndim > 1: x = x.mean(1)
    t, d = ticks(x, sr); print('%-50s %.1f ticks/s, >30 dB: %d  %s' % (f.split('/')[-1], len(t) / d, sum(j > 30 for _, j in t), [round(a, 2) for a, j in t if j > 25][:12]))
