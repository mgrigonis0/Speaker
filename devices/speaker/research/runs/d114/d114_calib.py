"""d114 stage B: choose the fast model's effective glottal leak per voice (one number: the leak as a share of the
render's least glottal area) from the saved engine checks, and report the residual per band (meas - pred, dB).
    python3 -I d114_calib.py  -> /home/claude/data/d114/calib.pkl, calib.txt"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, HERE); sys.path.insert(0, PROTO)
import d114_fast as FA
SH = (0.0, 0.25, 0.5, 0.75, 1.0)
out = {}; txt = []
for body in ('male', 'female'):
    os.environ['V2_BODY'] = body
    for m in [k for k in list(sys.modules) if k in ('cfg', 'v2', 'g_tract')]: del sys.modules[m]
    os.chdir(PROTO); import v2
    R = pickle.load(open('/home/claude/data/d114/calib_%s.pkl' % body, 'rb'))
    best = None
    for sh in SH:
        D = []
        for r in R:
            pred = FA.predict(r['frames'], r['f0'], r['ugk'], v2, sh * r['a0'] if sh > 0 else -1.0)
            fk = r['f0'] * np.arange(1, len(pred) + 1)
            D.append([np.nanmedian((r['meas'] - pred)[(fk >= a) & (fk < b)]) for a, b in FA.BANDS])
        D = np.array(D); rms = float(np.sqrt(np.nanmean(D ** 2)))
        line = '%s leak share %.2f  rms %.2f dB  median by band %s  spread (q1-q3) %s' % (body, sh, rms, ' '.join('%+.1f' % x for x in np.nanmedian(D, 0)),
               ' '.join('%.1f' % x for x in np.nanpercentile(D, 75, 0) - np.nanpercentile(D, 25, 0)))
        print(line, flush=True); txt.append(line)
        if best is None or rms < best[1]: best = (sh, rms, D)
    out[body] = dict(share=best[0], rms=best[1], resid=best[2], corr=np.nanmedian(best[2], 0), rows=[(r['vowel'], r['midi']) for r in R])
    txt.append('%s: chosen share %.2f, correction by band (added to the fast model) %s' % (body, best[0], ' '.join('%+.1f' % x for x in out[body]['corr'])))
pickle.dump(out, open('/home/claude/data/d114/calib.pkl', 'wb'))
open(os.path.join(HERE, 'calib.txt'), 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt[-1:]))
