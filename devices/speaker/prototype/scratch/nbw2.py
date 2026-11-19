import sys; sys.path.insert(0,'.')
import numpy as np, nose_tf as NT, v2
W=NT.W
(Am,Lm,vpm),(Av,Lv,vpv)=NT.frames('m')
nz=NT.nose_vtl('dang')
orig=NT.helm_Y
def helm_wall(a_n,l_n,V,R=6500.0,K=1e5):
    S=(36*np.pi*V**2)**(1/3)
    Zneck=1j*W*NT.RHO*l_n/a_n+2*np.sqrt(np.pi*a_n)/a_n**2*np.sqrt(W*NT.RHO*NT.MU/2)*l_n
    Ycav=1j*W*V/(NT.RHO*NT.C**2)+S/(R+K/(1j*W))
    return 1.0/(Zneck+1.0/Ycav)
Hv=NT.solve(Av,Lv,vpv,nz)[0]
for tag,f in (('sinus walls none (now)',orig),('sinus walls VTL R 6500',lambda a,l,V: helm_wall(a,l,V)),('sinus walls R 2000',lambda a,l,V: helm_wall(a,l,V,2000.0))):
    NT.helm_Y=f; H=NT.solve(Am,Lm,vpm,nz)[0]; pk,dp=NT.peaks(H); b=NT.bands(H)-NT.bands(Hv)
    d=20*np.log10(H); 
    # peakiness: std of dB over 200-2000 Hz after 1/3-octave smoothing removed
    s=(NT.F>200)&(NT.F<2000); sm=np.convolve(d,np.ones(15)/15,'same'); rough=float(np.std((d-sm)[s]))
    print('%-26s peaks %s dips %s B1 %d | ripple %.1f dB | m re aa %s err %.1f'%(tag,pk[:5],dp[:4],NT.bw(H,pk[0]),rough,np.round(b,1),np.abs(b-NT.TGT['aa']).mean()))
NT.helm_Y=orig
