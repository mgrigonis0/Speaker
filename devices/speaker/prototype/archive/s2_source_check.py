"""S2n: our glottal source (flow derivative, and the flow from the opening alone) vs an LF pulse of the same Rd."""
import sys; sys.path.insert(0,'.')
import numpy as np, s2_suite as T, phys_glottis as G
from tube_engine import lf_params, lf_value
BANDS=[(1000,2000),(2000,3000),(3000,4000),(4000,5200),(5200,6600),(6600,9000),(9000,11000),(11000,13000)]
def harm_bands(x, fs, f0):
    N=len(x); X=np.abs(np.fft.rfft(x*np.hanning(N))); f=np.fft.rfftfreq(N,1/fs)
    ks=np.arange(1,int(14000/f0)); pk=np.array([X[(f>k*f0-f0*.3)&(f<k*f0+f0*.3)].max() for k in ks])
    ref=20*np.log10(pk[(ks*f0>80)&(ks*f0<1000)].max())
    return [20*np.log10(pk[(ks*f0>=a)&(ks*f0<b)].max())-ref for a,b in BANDS], 20*np.log10(pk[0])-ref
def lf_src(Rd, f0, fs=176400, dur=0.5):
    p=lf_params(Rd); t=np.arange(int(dur*fs))*f0/fs; ph=t-np.floor(t)
    return np.array([lf_value(v,*p) for v in ph])
rows=[]
for name,tri,colk,ta in (('one-shape, hard contact (s3g-like)',2.0,1.0,0.2),('sectioned, soft contact (now)',4.0,0.03,0.27)):
    n=int(0.6*T.FS)
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(7*G.CMH2O*T.ramp(n),0.3,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=ta),colk=colk,tri=tri)
    m=T.mask_flow_metrics(Ug); f0=T.metrics(out,Ug,Ag,Ps,ach).get('f0')
    Rd=m['ac']*f0/(m['mfdr_Ls2']*1000*0.11)
    s=int(0.3*T.FS); d=np.gradient(Ug[s:])*T.FS
    b,h1=harm_bands(d,T.FS,f0)
    print(f'{name}: F0 {f0:.0f} Rd {Rd:.2f} | dU/dt bands '+' '.join(f'{v:6.1f}' for v in b)+f' | H1 {h1:5.1f}',flush=True)
    for R in (round(Rd,2),1.1):
        bl,h1l=harm_bands(lf_src(R,f0),176400,f0)
        print(f'   LF Rd {R:.2f}{" (ours)" if R==round(Rd,2) else " (typical modal)"}:           bands '+' '.join(f'{v:6.1f}' for v in bl)+f' | H1 {h1l:5.1f}',flush=True)
print('bands: 1-2k 2-3k 3-4k 4-5.2k 5.2-6.6k 6.6-9k 9-11k 11-13k; dB re strongest harmonic 80-1000 Hz of the flow derivative')
print('--- flow from the glottal opening alone (quasi-steady, constant pressure drop: no tract feedback) ---')
for name,tri,colk,ta in (('one-shape, hard',2.0,1.0,0.2),('sectioned, soft',4.0,0.03,0.27)):
    n=int(0.6*T.FS)
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(7*G.CMH2O*T.ramp(n),0.3,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=ta),colk=colk,tri=tri)
    f0=T.metrics(out,Ug,Ag,Ps,ach).get('f0'); s=int(0.3*T.FS)
    Ua=(Ag[s:]-ach)*np.sqrt(2*7*G.CMH2O/G.RHO)          # membranous part only
    b,_=harm_bands(np.gradient(Ua)*T.FS,T.FS,f0)
    b2,_=harm_bands(np.gradient(Ug[s:])*T.FS,T.FS,f0)
    print(f'{name}: area-only flow bands '+' '.join(f'{v:6.1f}' for v in b)+'\n'+' '*len(name)+'  actual glottal flow   '+' '.join(f'{v:6.1f}' for v in b2),flush=True)
