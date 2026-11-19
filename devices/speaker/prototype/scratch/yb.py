import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT
sy=LY.parse(*LN.LINES['row']); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); vp=np.asarray(art['vp'])
ev=sorted([(round(a,3),round(b,3),p) for k,p,a,b,*_ in art['events']]); print([e for e in ev if 2.7<e[0]<3.9])
notes,vt,_,_=SC.timeline(sy); print([(round(t,2),v) for t,v in vt if 2.5<t<4.0])
for t in np.arange(float(sys.argv[1]),float(sys.argv[2]),0.02):
    i=int(t*v2.CPS); H=NT.solve(np.maximum(A[i],v2.FLOOR),Ls[i],vp[i],NT.nose_default())[0]; pk=NT.peaks(H,150,4000)[0]
    print('%.2f minA %.2f F1 %4d F2 %4d F3 %4d'%(t,A[i,int(0.3*A.shape[1]):].min(),pk[0],pk[1],pk[2] if len(pk)>2 else 0))
