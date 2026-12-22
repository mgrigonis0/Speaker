import sys, numpy as np; sys.path.insert(0, '.')
from scipy.io import wavfile
import ctc_align as C
sr, x = wavfile.read('m1M_pair.wav'); x = x.astype(float)
g = np.where(np.convolve(np.abs(x) < 1, np.ones(int(0.6*sr)), 'same') >= int(0.6*sr)-1)[0]
mid = int(g.mean()); r, o = x[:mid], x[mid:]
for nm, y in (('real', r), ('ours', o)):
    a = C.align(y, sr, 'where everything seemed so easy with you')
    print(nm, ' '.join('%s%.2f' % (c, t0) for c, t0, t1 in a))
