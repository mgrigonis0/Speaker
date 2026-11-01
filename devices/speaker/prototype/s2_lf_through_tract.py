"""S2n: an LF source (Fant 1995 Rd) through our sung /a/ tract (S1 transfer function), vs VocalSet and our render."""
import sys; sys.path.insert(0,'.')
import numpy as np, phys_tract as PT, vt_model as V
from tube_engine import lf_params, lf_value
BANDS=[(2000,3000),(3000,4000),(4000,5200),(5200,6600),(6600,9000),(9000,11000),(11000,13000),(13000,16000)]
A,L=V.sung('aa'); arr,keys=PT.build_voice(A,L,sub=True)
f,Hdb=PT.transfer(arr,keys); H=10**(Hdb/20)
for Rd in (0.78,1.1):
    for f0 in (131.,147.,165.):
        p=lf_params(Rd); fs=176400; t=np.arange(int(0.5*fs))*f0/fs; ph=t-np.floor(t)
        d=np.array([lf_value(v,*p) for v in ph]); X=np.abs(np.fft.rfft(d*np.hanning(len(d)))); fx=np.fft.rfftfreq(len(d),1/fs)
        ks=np.arange(1,int(16000/f0)); hk=ks*f0
        dU=np.array([X[(fx>h-f0*.3)&(fx<h+f0*.3)].max() for h in hk])
        U=dU/(2*np.pi*hk)                              # flow harmonics
        rad=U*np.interp(hk,f,H)                         # radiated (transfer = radiated dU/dt per volume impulse)
        db=20*np.log10(rad); db-=db.max()
        row=[db[(hk>=a)&(hk<b)].max() for a,b in BANDS]
        print(f'LF Rd {Rd} F0 {f0:.0f} through our /a/ tract: '+' '.join(f'{v:6.1f}' for v in row))
print('VocalSet male /a/ (median):                  -17.2  -25.5  -44.3  -49.7  -44.2  -54.4  -57.9  -61.0')
print('our render s2l_aa_plain:                     -11.7  -29.3  -26.5  -40.4  -39.2  -33.3  -35.6  -57.0')
