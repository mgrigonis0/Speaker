"""Collision vs peak closing speed (DeJonckere & Lebacq 2020 method): closing rate of the glottal area at the
fastest contact growth (EGG-derivative peak) over the peak closing rate in the closing phase. S2m."""
import sys; sys.path.insert(0,'.')
import numpy as np, s2_suite as T, phys_glottis as G
from scipy.signal import butter, sosfiltfilt
def ratio(colk, tri=4.0, ta=0.27, P=7.0, ct=0.3):
    n=int(0.6*T.FS)
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(P*G.CMH2O*T.ramp(n),ct,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=ta),colk=colk,tri=tri)
    s=int(0.3*T.FS); sos=butter(2,3000,fs=T.FS,output='sos')
    A=sosfiltfilt(sos,Ag[s:]); C=sosfiltfilt(sos,0.5*(c1[s:]+c2[s:]))
    dA=np.gradient(A)*T.FS; dC=np.gradient(C)*T.FS
    T0=int(T.FS/T.metrics(out,Ug,Ag,Ps,ach).get('f0'))
    rs=[]
    for st in range(0,len(A)-T0,T0):
        seg=slice(st,st+T0); i=st+np.argmax(dC[seg])          # collision: fastest contact growth (EGG-derivative peak)
        j0=max(st,i-T0//2); mx=-dA[j0:i+1].min()
        if mx>0: rs.append(-dA[i]/mx)
    return np.median(rs)
for tri,colk in ((2.0,1.0),(4.0,1.0),(4.0,0.03)):
    print(f'tri {tri:.0f} colk {colk}: closing rate at collision / peak closing rate = {ratio(colk,tri):.2f}   (real: 0.1-0.3 up to ~78 dB, up to 0.7 loud)', flush=True)
