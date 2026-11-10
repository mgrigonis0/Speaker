import sys; sys.path.insert(0,'.')
import numpy as np, json, s2_suite as T, phys_glottis as G, s2_closure_anatomy as D
A0=np.array(T.A_SUNG,float); print('MRI epilarynx first 3 cm areas:', np.round(A0[:int(round(3.0/(T.L_SUNG/len(A0))))],2))
res={}
for w in (None,0.6,1.0,1.5):
    if w is None: a=None
    else:
        A2=A0.copy(); k=int(round(3.0/(T.L_SUNG/len(A2)))); A2[:k]=np.maximum(A2[:k],w); a=G.build(A2,T.L_SUNG)
    for P in (5.7,10.0):
        m=D.analyse(P,a); res[f'{w}_{P}']=m
        print(f'epi {w} P {P}: F0 {m["F0"]} NAQ flow {m["naq_flow"]} qs {m["naq_qs"]} area {m["naq_area"]} | MFDR {m["mfdr_flow"]:.0f} | Psup min {m["psup_min_cm"]:.1f} Psub max {m["psub_max_cm"]:.1f} dP@MFDR x{m["dP_at_mfdr_rel"]}',flush=True)
json.dump(res,open('../renders/s2v_epilarynx_sweep.json','w'),indent=1)
