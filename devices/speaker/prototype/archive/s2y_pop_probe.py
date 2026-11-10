"""S2y: three-note /a e i/ phrase at adduction 0.45, 5.7 cmH2O: >6 kHz click events and the CT command / reflex correction around the note starts (chunks 100, 200)."""
import sys; sys.path.insert(0,'.')
import numpy as np, singer as S, s3g_soft as Q
from scipy.signal import butter, sosfilt
PH=[(50,1.0,'aa'),(52,1.0,'ey'),(53,1.0,'ii')]
S.POSTURE=dict(S.POSTURE,LCA=0.45,IA=0.45); S.ENGINE_TAG=S.ENGINE_TAG.replace('_lca.5','_lca0.45')
y,log=S.sing(PH,P0=5.7)
fs=44100; hp=sosfilt(butter(6,6000,'highpass',fs=fs,output='sos'),y); h=int(.002*fs); k=len(y)//h
e=np.sqrt(np.mean(hp[:k*h].reshape(k,h)**2,1)); full=np.sqrt(np.mean(y[:k*h].reshape(k,h)**2,1))
v=full>0.1*np.median(full[full>0.03*full.max()]); m=np.median(e[v])
print('events >8x:',[(round(i*0.002,3),round(e[i]/m,1)) for i in np.flatnonzero(v&(e>8*m))])
for b in (100,200):
    print('chunk',b,'corr before/at:',[round(x,4) for x in log['corr'][b-3:b+3]],' cmd:',[round(x,4) for x in log['cmd'][b-3:b+6]])
