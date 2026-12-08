import sys, os; sys.path.insert(0,'.'); import cfg, voice, score as SC, v2, numpy as np
cap={}; _e=SC.ear
def ec(*a,**k):
    r=_e(*a,**k); cap['o']=r[0]; return r
SC.ear=ec
y,sr,a,M=voice.sing('saw',[(55,1.6)])
o=cap['o']; ag=np.asarray(o[2],float); FS=v2.FS; s=ag[int(0.6*FS):int(1.25*FS)]
yy=np.asarray(o[0],float)[int(0.6*sr):int(1.25*sr)]
X=np.abs(np.fft.rfft(yy*np.hanning(len(yy))))**2; f=np.fft.rfftfreq(len(yy),1/sr)
b=lambda lo,hi: 10*np.log10(X[(f>=lo)&(f<hi)].sum())
print(os.environ.get('TAG'), 'ag min %.4f p5 %.4f closed-frac(<0.002) %.2f | 1-2.8k re 0.2-1k %.1f dB, 2.2-3.5k re 0.2-1k %.1f dB' % (s.min(), np.percentile(s,5), (s<0.002).mean(), b(1000,2800)-b(200,1000), b(2200,3500)-b(200,1000)))
