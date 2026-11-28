"""d37: least-effort vowels. Targets whose formants were fitted with a needlessly narrow channel (no articulatory reason:
the pharynx pinched in the o's, d37 audit) are refitted to the same F1-F4 with the tract's floor raised (GV.V_MIN_A), the
person's posture prior as before. -> renders/g_open_d37.json {key: x, F, F_was, amin}; score uses it with SPEAKER_VOPEN=1.
    python3 d37_vopen.py [floor=0.4]"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_vowels as GV, g_cons as GC, score as S
floor = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
KEYS = os.environ.get('VOPEN_KEYS', 'oy0 aw1p ow0 ow1p ow0m ow0p ow1n ow1m ow1 oo').split()
OUTF = os.environ.get('VOPEN_OUT', os.path.join(HERE, '..', 'renders', 'g_open_d37.json'))
T = S.targets(); A = GV.GTR.anatomy(GV.REF); R = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['R']
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
out = {}
for k in KEYS:
    if k not in T: continue
    x = np.array(T[k], float); F, a, seg = GV.formants(A, x, R)
    nl = max(1, int(round((GV.MALE_LIP + x[8]) / GV.GTR.STEP))); am0 = float(np.min(a[2:-nl]))
    GV.V_MIN_A = floor
    x2, _ = GC.fit_acoustic(k, np.array(F, float), np.array([1.0, 1.0, 0.5, 0.2]), [x] + [np.array(G[v]['x']) for v in ('o', 'a')])
    F2, a2, seg2 = GV.formants(A, x2, R); nl2 = max(1, int(round((GV.MALE_LIP + x2[8]) / GV.GTR.STEP)))
    out[k] = dict(x=np.round(x2, 4).tolist(), F=np.round(F2).tolist(), F_was=np.round(F).tolist(), amin=round(float(np.min(a2[2:-nl2])), 3), amin_was=round(am0, 3))
    print('%-5s F %s -> %s   narrowest %.3f -> %.3f' % (k, np.round(F[:3]), np.round(F2[:3]), am0, out[k]['amin']), flush=True)
json.dump(out, open(OUTF, 'w'), indent=1)
