"""d34: open vowels that keep opening (resonance tuning past /a/). Sopranos raise R1 with the note by opening the jaw
(R1 ~ F0 up to ~1 kHz: Joliveau, Smith & Wolfe 2004; jaw opening grows with pitch: Sundberg & Skoog 1997); our aa / ae
were the end of the opening line, so a note near their F1 (614 Hz) locked under it (d34_range: both bodies ~560-680 Hz).
Fit (d27's cost, posture prior, physical limits): F1 = TARGET, F2-F4 kept from the base vowel, lips wider (LIP_X x the
base's area). -> renders/g_open_d34.json  KEY e.g. aa_900. python3 d34_openfit.py aa 900,1050,1200 [LIP_X]"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d31_owfit as O
base = sys.argv[1]; F1S = [float(v) for v in sys.argv[2].split(',')]; LX = float(sys.argv[3]) if len(sys.argv) > 3 else 1.4
OUT = os.path.join(HERE, '..', 'renders', 'g_open_d34_%s.json' % base)
b = O.L2[base]; t0 = np.array(b['target'], float); res = {}
prev = np.array(b['x'])
for f1 in F1S:
    t = t0.copy(); t[0] = f1
    x, F, la = O.fitlip(t, float(b['lipA']) * LX, [prev, np.array(b['x'])])
    prev = x; key = '%s_%d' % (base, f1)
    res[key] = dict(x=x.round(4).tolist(), F=np.round(F).tolist(), target=np.round(t).tolist(), lipA=round(la, 2))
    print(key, 'F', np.round(F[:3]).astype(int), 'lip %.2f' % la, 'x', np.round(x, 2), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
