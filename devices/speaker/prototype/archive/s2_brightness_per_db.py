"""S2s: brightening of high bands per dB of radiated level over a pressure sweep (steady tones, singer config)."""
import sys; sys.path.insert(0,'.')
import numpy as np, s2_suite as T, phys_glottis as G, singer as S
BANDS=[(4500,8000),(5200,6600),(11000,13000)]
def bandlev(y,fs=44100):
    Y=np.abs(np.fft.rfft(y*np.hanning(len(y))))**2; f=np.fft.rfftfreq(len(y),1/fs)
    ref=10*np.log10(Y[(f>80)&(f<1000)].sum())
    return [10*np.log10(Y[(f>=a)&(f<b)].sum())-ref for a,b in BANDS], 10*np.log10(np.mean(y**2))
ta_mode=sys.argv[1]
rows=[]
for P in (4,5,7,10,13):
    ta=S.ta_of(P) if ta_mode=='sched' else float(ta_mode)
    n=int(0.8*T.FS)
    (out,Ug,Ag,Ps,c1,c2),ach=T.sim(P*G.CMH2O*T.ramp(n),0.3,dict(LCA=0.5,IA=0.5,PCA=0.0,TA=ta))
    s=int(0.35*T.FS); y=G.to44(out[s:]); b,lev=bandlev(y); rows.append([lev]+b)
    print(f'TA {ta_mode} P {P}: level {lev:6.1f}  bands '+' '.join(f'{v:6.1f}' for v in b),flush=True)
r=np.array(rows)
print(f'TA {ta_mode}: brightening per dB of level: '+'  '.join(f'{a}-{b}: {np.polyfit(r[:,0],r[:,i+1],1)[0]:.2f}' for i,(a,b) in enumerate(BANDS)))
