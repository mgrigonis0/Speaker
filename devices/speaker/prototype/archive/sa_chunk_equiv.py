"""Stage A: chunked simulator == plain simulator? Steady /a/, 10 cmH2O, CT 0.45: simulate_bcm vs simulate_bcm_chunk in
1760-sample chunks with state carried (as singer.sing does). Reports max |difference| of glottal flow and output.
Usage (from prototype/): python3 sa_chunk_equiv.py"""
import sys; sys.path.insert(0, '.')
import numpy as np
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
A_, L_ = V.sung('aa'); arr, k = G.build(A_, L_)
n = 1760 * 40; post = dict(S.POSTURE, TA=float(S.ta_of(10.0))); prm, ach = T.prm_for(n, 0.45, post)
Pl = 10.0 * G.CMH2O * T.ramp(n)
y, Ug = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                       arr['bt'], arr['bA'], arr['blen'], n, k['glottis_b'], Pl, prm, T.CD, np.full(n, ach), S.COLK, 1.0,
                       S.TRI, 1, T.DCFIX)[:2]
NS, NB = len(arr['A']), len(arr['bl'])
st = [np.zeros(NS), np.zeros(NB), np.zeros(NS), np.zeros(NS), np.zeros(NB), np.zeros(2 * G.NSLICE * (G.NV + 1)), np.zeros(2)]
ulp = np.zeros(NB); nh = len(G.HF_FC) if hasattr(G, 'HF_FC') else 3
hfs = np.zeros(nh * NB + nh * NS)
yc = np.zeros(n); uc = np.zeros(n); CH = 1760
for i in range(n // CH):
    s0 = i * CH; r0 = s0 // T.CD; r1 = r0 + CH // T.CD + 1
    o = G.simulate_bcm_chunk(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                             arr['bt'], arr['bA'], arr['blen'], CH, k['glottis_b'], Pl[s0:s0 + CH].copy(), prm[r0:r1], T.CD,
                             np.full(CH, ach), S.COLK, 1.0, S.TRI, *st, Ulp=ulp, hfst=hfs)
    yc[s0:s0 + CH] = o[0]; uc[s0:s0 + CH] = o[1]
print('bands', nh, ' max|dUg| / max|Ug|', float(np.max(np.abs(Ug - uc)) / np.max(np.abs(Ug))),
      ' max|dy| / max|y|', float(np.max(np.abs(y - yc)) / np.max(np.abs(y))))
