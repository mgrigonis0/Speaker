"""d44: VocalTractLab (JD3) held /a/ at G3: vowel band levels re broadband vs lung pressure and glottal shape (modal /
pressed / breathy).  python3 d44_vtlglot.py"""
import numpy as np, vocaltractlab_cython as v
from scipy.signal import welch
B=[(0,1000),(1000,2000),(2000,4000),(4000,6000),(6000,8000),(8000,11000),(11000,16000)]
tract=v.get_shape('a','tract')
def run(P_cm, shape='modal', f0=146.8):
    g=v.get_shape(shape,'glottis').copy(); g[0]=f0; g[1]=P_cm*980
    n=int(1.0*400.909)
    T=np.tile(tract,(n,1)); G=np.tile(g,(n,1))
    y=np.asarray(v.synth_block(T,G),float); s=y[int(0.4*44100):int(0.9*44100)]
    f,Pw=welch(s,44100,nperseg=2048); df=f[1]-f[0]; tot=Pw.sum()*df
    return [10*np.log10(Pw[(f>=a)&(f<b)].sum()*df/tot) for a,b in B], 10*np.log10(np.mean(s**2))
for shape in ['modal','pressed','breathy']:
    for P in [5.7,8,11,14]:
        b,L=run(P,shape); print('%-8s P %4.1f  level %6.1f  bands %s'%(shape,P,L,' '.join('%.1f'%x for x in b)))
