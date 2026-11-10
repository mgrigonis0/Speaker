"""S2o: how much the tract feedback adds to the glottal flow (actual vs opening-alone), vs epilarynx width."""
import sys; sys.path.insert(0,'.')
import numpy as np, s2_suite as T, phys_glottis as G
exec(open('/tmp/srccmp.py').read().split("rows=[]")[0])
A0=np.array(T.A_SUNG,float); L0=T.L_SUNG; k=int(round(3.0/(L0/len(A0))))
Aw=A0.copy(); Aw[:k]=np.maximum(Aw[:k],1.0)
cases=[('MRI /a/ (epilarynx 0.2-0.5 cm2)',(T.arr,T.keys)),('epilarynx widened to 1.0 cm2',G.build(Aw,L0)),('uniform 3 cm2 tube',G.build(np.full(len(A0),3.0),L0))]
for name,ak in cases:
    n=int(0.6*T.FS)
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(7*G.CMH2O*T.ramp(n),0.3,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=0.27),a=ak,colk=0.03,tri=4.0)
    f0=T.metrics(out,Ug,Ag,Ps,ach).get('f0'); s=int(0.3*T.FS); m=T.mask_flow_metrics(Ug)
    Ua=(Ag[s:]-ach)*np.sqrt(2*7*G.CMH2O/G.RHO)
    b,_=harm_bands(np.gradient(Ua)*T.FS,T.FS,f0); b2,_=harm_bands(np.gradient(Ug[s:])*T.FS,T.FS,f0)
    print(f'{name}: F0 {f0:.0f} AC {m["ac"]:.0f}\n   opening alone  '+' '.join(f'{v:6.1f}' for v in b)+'\n   actual flow    '+' '.join(f'{v:6.1f}' for v in b2)+'\n   feedback adds  '+' '.join(f'{v2-v1:6.1f}' for v1,v2 in zip(b,b2)),flush=True)
print('bands: 1-2k 2-3k 3-4k 4-5.2k 5.2-6.6k 6.6-9k 9-11k 11-13k')
