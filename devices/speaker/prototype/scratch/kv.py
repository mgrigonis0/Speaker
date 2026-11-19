import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, d14_line_f0 as L
from scipy.signal import welch
B=((500,1000),(1000,2000),(2000,4000),(4000,8000))
ug,f0,cmd,art,y=L.render(*LN.LINES['moon'],ear=True)
k=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]; sr=44100
x=y[int((k[1]-0.004)*sr):int((k[1]+0.020)*sr)]
f,P=welch(x*np.hanning(len(x)),sr,nperseg=len(x)); e=np.array([P[(f>=a)&(f<b)].sum() for a,b in B])
print(sys.argv[1],np.round(10*np.log10(e/e.sum()),1),' total %.1f dB'%(10*np.log10(e.sum())))
