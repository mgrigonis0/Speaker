"""d99: the ng -> vowel release ("sing a", "song so"): per frame around each ng's end, the velum port (vp), the oral tract's
narrowest open area (aopen) and where it is, the tract length; then the trace's pressure drop at the narrowest cell and the
radiated level's jump, to see whether the tract closes completely (velum shut before the tongue lets go: a g burst).
    V2_BODY=female python3 -I d99_ng.py [shift]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP, v2
v2.TRACE = 1
sh = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
y, fs, art = LP.render_ours('sing a song so', [(55 + sh, .5), (53 + sh, .4), (55 + sh, .6), (57 + sh, .8)])
y = np.nan_to_num(np.asarray(y, float)); n = len(art['vp']); dur = len(y) / fs; dt = dur / n
ao = np.asarray(art['aopen']); vp = np.asarray(art['vp']); tr = v2.LAST_TRACE
for e in art['events']:
    if e[1] != 'ng': continue
    print('== ng %.3f-%.3f' % (e[2], e[3]))
    for t in np.arange(e[3] - 0.05, e[3] + 0.06, 0.005):
        i = min(int(t / dt), n - 1); k = int(np.argmin(ao[i][:-3])); j = int(t * v2.FS)
        dp = tr[j, 4] / 980 if tr is not None and j < len(tr) else float('nan')
        print('%+4.0f ms  vp %.3f  oral min %.3f @cell %2d  dP %.2f cmH2O  |y| %.3f' % ((t - e[3]) * 1000, vp[i], ao[i][k], k, dp, np.abs(y[int(t * fs):int((t + 0.005) * fs)]).max()))
