import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, asr_suite as A, lyrics as LY, score as SC, v2
from scipy.io import wavfile
from collections import defaultdict
tag = sys.argv[1]; D = defaultdict(list)
for ln in A.SUITE:
    fn = '../renders/asr/%s/%s.wav' % (tag, ln)
    if not os.path.exists(fn): continue
    T, N = A.SUITE[ln]; art = SC.build(LY.parse(T, N), v2.CPS)
    sr, x = wavfile.read(fn); P = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=400)
    t = P.xs(); f = P.selected_array['frequency']
    for e in art['events']:
        if e[3] - e[2] < 0.02: continue
        s = (t >= e[2]) & (t < e[3]); D[e[1]].append(np.mean(f[s] > 0) if s.any() else 0)
print(tag, ' '.join('%s:%.2f' % (k, np.mean(D[k])) for k in ('b', 'd', 'g', 'jh', 'v', 'dh', 'z', 'm', 'n', 'l', 'r', 'w', 'p', 't', 'k', 's', 'f') if k in D))
