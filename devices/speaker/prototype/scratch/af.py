import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT
sy=LY.parse(*LN.LINES['moon']); art=SC.build(sy,v2.CPS)
A=np.array(art['aopen']); Ls=np.asarray(art['lens'])
for t in (1.85,2.00,2.03,2.06,2.09,2.11,2.13,2.15,2.20):
    i=int(t*v2.CPS); a=np.maximum(A[i],v2.FLOOR); n=len(a)
    H=NT.solve(a,Ls[i],0.0,NT.nose_default())[0]; pk=NT.peaks(H,100,4000)[0][:4]
    print('%.2f L %.1f  areas (glottis->lips, every 4th): %s | min %.3f at cell %d/%d | formants %s'%(t,Ls[i],' '.join('%.2f'%x for x in a[::4]),a.min(),a.argmin(),n,pk))
