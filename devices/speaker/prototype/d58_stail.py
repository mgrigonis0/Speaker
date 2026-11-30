import os, sys, numpy as np
sys.path.insert(0, '.')
import voice
from scipy.signal import welch
y, sr, art, M = voice.sing('a sea', [(48, 0.5), (48, 0.8)])
y = np.asarray(y, float)
ev = [e for e in art['events'] if e[1] == 's'][0]; a, b = ev[2], ev[3]
s = y[int((a + .25 * (b - a)) * sr):int((b - .25 * (b - a)) * sr)]
f, P = welch(s, sr, nperseg=2048)
def L(lo, hi): return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-30)
r = L(4000, 8000)
print(os.environ.get('TAG'), 's %.0f ms' % ((b - a) * 1000), ' '.join('%d-%dk %+.1f' % (lo // 1000, hi // 1000, L(lo, hi) - r) for lo, hi in ((2000, 4000), (8000, 10000), (10000, 12000), (12000, 16000), (16000, 20000), (20000, 30000))))
