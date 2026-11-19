import sys; sys.path.insert(0,'.')
import numpy as np, v2, score as SC, nose_tf as NT
from scipy.signal import csd, welch, resample_poly
(Am,Lm,vpm),(Av,Lv,vpv)=NT.frames('m')
def run(A,L,vp):
    nf=int(2.0*v2.CPS); AA=np.repeat(A[None,:],nf,0); N=int(nf/v2.CPS*v2.FS)
    f0=np.linspace(100,230,nf)
    y,ug,ag=v2.synth(AA,np.full(nf,L),np.full(nf,vp),np.ones(nf),f0,SC.breath(f0,v2.CPS,N),teeth=np.full(nf,1.9),holds=[])
    y=np.asarray(y,float)[int(0.4*44100):]; u=resample_poly(np.asarray(ug,float),1,4)[int(0.4*44100):][:len(y)]
    f,Puy=csd(u,y,44100,nperseg=8192); _,Puu=welch(u,44100,nperseg=8192)
    return f,np.abs(Puy)/Puu
f,Hm=run(Am,Lm,vpm)
H=NT.solve(Am,Lm,vpm,NT.nose_default())[0]
Hi=np.interp(NT.F,f,Hm)
d1=20*np.log10(Hi); d2=20*np.log10(H); s=(NT.F>200)&(NT.F<2000)
d1-=d1[s].max(); d2-=d2[s].max()
for fr in range(150,2000,25):
    j=np.argmin(abs(NT.F-fr)); print(fr, round(d1[j],1), round(d2[j],1))
print('v2 peaks',NT.peaks(Hi,150,3000)[0][:8],' B1 v2 %d model %d'%(NT.bw(Hi,NT.peaks(Hi,200,400)[0][0]),NT.bw(H,315)))
