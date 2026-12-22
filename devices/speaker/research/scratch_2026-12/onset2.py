import sys, numpy as np
sys.path.insert(0,'.')
import cfg, voice
y,sr,art,M=voice.sing('a[AA1] a[AA1]',[(48,1.0),(50,1.0)]); y=np.asarray(y,float)
w=int(0.01*sr); e=np.array([20*np.log10(np.sqrt(np.mean(y[i:i+w]**2))+1e-9) for i in range(0,len(y)-w,w)])
pk=np.percentile(e,95); i0=np.argmax(e>pk-40)
print('starts %.2f s; 10 ms steps from start (dB re steady):'%(i0*0.01), np.round(e[i0:i0+25:2]-pk,1))
