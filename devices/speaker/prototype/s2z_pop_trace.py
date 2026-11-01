"""S2z: trace the isolated pop of the vowel phrase (adopted config, 5.7 cmH2O, ~2.04 s): wraps
phys_glottis.simulate_bcm_chunk to keep, per 10 ms chunk, the inputs (mean lung pressure, CT/TA/LCA-derived prm
rows: stiffness, x01/x02 rest gaps, chink) and outputs (glottal flow, area, contact). Prints chunks 195-215.
Usage (from prototype/): python3 s2z_pop_trace.py [first_chunk last_chunk]"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import phys_glottis as G, singer as S
PHRASE = [(50, 1.0, 'aa'), (52, 1.0, 'ey'), (53, 1.0, 'ii'), (52, 1.0, 'oo'), (50, 1.6, 'uu')]
orig = G.simulate_bcm_chunk; rec = []


def wrap(*a, **k):
    o = orig(*a, **k)
    prm = a[15]; Pl = a[14]; ach = a[17]
    A = a[0]; rec.append(dict(Amin=float(np.sort(A)[0]), Amin2=float(np.sort(A)[1]), Aend=float(np.sort(k['A_end'])[0]) if 'A_end' in k else float('nan'), P=float(np.mean(Pl)) / G.CMH2O, x01=float(np.mean(prm[:, 13])), x02=float(np.mean(prm[:, 14])),
                    dx02=float(prm[-1, 14] - prm[0, 14]), k1=float(np.mean(prm[:, 3])), ach=float(np.mean(ach)),
                    ug=np.asarray(o[1]).copy(), ag=np.asarray(o[2]).copy(), c1=np.asarray(o[4]).copy(), c2=np.asarray(o[5]).copy()))
    return o


G.simulate_bcm_chunk = wrap
y, log = S.sing(PHRASE, P0=5.7)
print('output tuple check: lens', [len(np.atleast_1d(x)) for x in orig.__wrapped__ if False] if False else '')
for i in [int(x) for x in sys.argv[1:3]] and range(int(sys.argv[1]), int(sys.argv[2])) or range(195, 216):
    r = rec[i]
    print(f"chunk {i} Amin {r['Amin']:.3f}/{r['Amin2']:.3f} end {r['Aend']:.3f}  t {i/100:.2f}  P {r['P']:.2f}  x01 {r['x01']*10:.3f} mm  x02 {r['x02']*10:.3f} mm (d {r['dx02']*10:+.4f})  "
          f"k1 {r['k1']:.0f}  chink {r['ach']*100:.2f} mm2 | Ug max {r['ug'].max():.0f} min {r['ug'].min():.0f}  "
          f"Ag max {r['ag'].max():.4f}  contact {np.mean((r['c1']>0)|(r['c2']>0)):.2f}  cmd {log['cmd'][i]:.4f} ta {log['ta'][i]:.3f}", flush=True)
np.save('/tmp/pop_ug.npy', np.concatenate([r['ug'] for r in rec[190:220]]))
np.save('/tmp/pop_ag.npy', np.concatenate([r['ag'] for r in rec[190:220]]))
