"""S2t: brightening per dB of level split into the opening alone (A_g sqrt(2P/rho)), the actual glottal flow, and the radiated sound."""
import sys; sys.path.insert(0,'.')
import numpy as np, s2_suite as T, phys_glottis as G, singer as S
BANDS=[(4500,8000),(5200,6600),(11000,13000)]
def bl(x,fs):
    X=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2; f=np.fft.rfftfreq(len(x),1/fs)
    ref=10*np.log10(X[(f>80)&(f<1000)].sum()); return [10*np.log10(X[(f>=a)&(f<b)].sum())-ref for a,b in BANDS]
rows=[]
for P in (4,5.7,7,10):
    n=int(0.8*T.FS); ta=float(S.ta_of(P))
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(P*G.CMH2O*T.ramp(n),0.3,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=ta))
    s=int(0.35*T.FS); y=G.to44(out[s:]); lev=10*np.log10(np.mean(y**2))
    Ua=(Ag[s:]-ach)*np.sqrt(2*P*G.CMH2O/G.RHO)
    a=bl(np.gradient(Ua)*T.FS,T.FS); u=bl(np.gradient(Ug[s:])*T.FS,T.FS); r=bl(y,44100)
    m=T.mask_flow_metrics(Ug,t0=0.35)
    rows.append([lev]+a+u+r)
    print(f'P {P}: level {lev:5.1f} AC {m["ac"]:4.0f} MFDR {m["mfdr_Ls2"]:4.0f} | opening '+' '.join(f'{v:6.1f}' for v in a)+' | flow '+' '.join(f'{v:6.1f}' for v in u)+' | radiated '+' '.join(f'{v:6.1f}' for v in r),flush=True)
R=np.array(rows); lv=R[:,0]
for name,off in (('opening alone',1),('actual flow',4),('radiated',7)):
    print(f'{name:14s} dB per dB of level: '+'  '.join(f'{BANDS[i][0]}-{BANDS[i][1]}: {np.polyfit(lv,R[:,off+i],1)[0]:.2f}' for i in range(3)))
