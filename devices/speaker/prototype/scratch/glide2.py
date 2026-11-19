import sys; sys.path.insert(0,'.')
import numpy as np, v2, score as SC, nose_tf as NT, lines as LN, lyrics as LY
from scipy.signal import csd, welch, resample_poly
sy=LY.parse(*LN.LINES['moon']); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); th=np.asarray(art['teeth'])
for t in (2.06,2.11,2.20):
    i=int(t*v2.CPS); a=np.maximum(A[i],v2.FLOOR)
    nf=int(2.0*v2.CPS); AA=np.repeat(a[None,:],nf,0); N=int(nf/v2.CPS*v2.FS); f0=np.linspace(100,230,nf)
    y,ug,ag=v2.synth(AA,np.full(nf,Ls[i]),np.zeros(nf),np.ones(nf),f0,SC.breath(f0,v2.CPS,N),teeth=np.full(nf,th[i]),holds=[])
    y=np.asarray(y,float)[int(0.4*44100):]; u=resample_poly(np.asarray(ug,float),1,4)[int(0.4*44100):][:len(y)]
    f,Puy=csd(u,y,44100,nperseg=8192); _,Puu=welch(u,44100,nperseg=8192); Hm=np.abs(Puy)/Puu
    Hi=np.interp(NT.F,f,Hm); H=NT.solve(a,Ls[i],0.0,NT.nose_default())[0]
    print('%.2f teeth %.2f | v2 peaks %s | model peaks %s'%(t,th[i],NT.peaks(Hi,150,3000)[0][:5],NT.peaks(H,150,3000)[0][:4]))
