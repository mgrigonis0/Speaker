"""d44: our vowel spectrum and s level re the vowel on a sung a-sa (G3), under the environment (lung pressure, fold adduction).
    SPEAKER_BREATH_P=11 V2_GEO_XR1=0.015 python3 d44_effort.py"""
import os, sys, numpy as np
sys.path.insert(0,'/home/claude/speaker/devices/speaker/prototype'); os.environ.setdefault('SUITE_SET','3')
import line_probe as LP, score as SC, lyrics as LY, d42_fric as D
from scipy.signal import welch
B=[(0,1000),(1000,2000),(2000,4000),(4000,6000),(6000,8000),(8000,11000),(11000,16000)]
V_=os.environ.get('VOW','AA1'); txt='a[%s] c[S %s]'%(V_,V_); N=[(50,0.6),(50,0.6)]
y,fs,art=LP.render_ours(txt,N); y=np.asarray(y,float)
notes,vt,ev,Te=SC.timeline(LY.parse(txt,N)); e=[q for q in ev if q[1]=='S'][0]
v=y[int((vt[0][0]+0.15)*fs):int((e[2]-0.05)*fs)]
f,P=welch(v,fs,nperseg=2048); df=f[1]-f[0]; tot=P.sum()*df
bands=[10*np.log10(P[(f>=a)&(f<b)].sum()*df/tot) for a,b in B]
s=y[int((e[2]+0.2*(e[3]-e[2]))*fs):int((e[3]-0.2*(e[3]-e[2]))*fs)]
print(os.environ.get('TAGX'),'vowel bands',' '.join('%.1f'%b for b in bands),' s re vowel %.1f'%(10*np.log10(np.mean(s**2)/np.mean(v**2))), 'vowel abs %.1f'%(10*np.log10(np.mean(v**2))))
