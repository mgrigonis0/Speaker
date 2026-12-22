import sys, numpy as np
sys.path.insert(0,'.')
import cfg, voice
y,sr,art,M=voice.sing('row row row your boat',[(48,1),(48,1),(48,.75),(50,.25),(52,1.6)]); y=np.asarray(y,float)
ed=np.r_[0,np.cumsum([d for m,d in art['notes']])]; vt=[t for t,v in art['vowel_targets']]
w=int(0.01*sr); e=np.array([20*np.log10(np.sqrt(np.mean(y[i:i+w]**2))+1e-9) for i in range(0,len(y)-w,w)])
pk=e.max(); first=np.argmax(e>pk-40)*0.01; v0=vt[0]
def lvl(a,b): return 20*np.log10(np.sqrt(np.mean(y[int(a*sr):int(b*sr)]**2)))
print('lead %.3f  sound starts %.3f  vowel at %.3f | note1 early/late %.1f / %.1f dB, note2 early/late %.1f / %.1f' % (ed[1]-1, first, v0,
  lvl(v0, v0+.12)-pk, lvl(v0+.4, v0+.6)-pk, lvl(vt[2], vt[2]+.12)-pk, lvl(vt[2]+.4,vt[2]+.6)-pk))
