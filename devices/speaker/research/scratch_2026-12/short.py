import sys, numpy as np
sys.path.insert(0,'.')
import cfg, v2, voice, score as SC
def lv(text, notes):
    y,sr,art,M=voice.sing(text,notes); y=np.asarray(y,float)
    ed=np.r_[0,np.cumsum([d for m,d in art['notes']])]; vts=[t for t,v in art['vowel_targets']]; out=[]
    for i,(m,d) in enumerate(notes):
        a,b=ed[i],ed[i+1]; t0=next((t for t in vts if a-1e-6<=t<b),a); t1=min(b,t0+d); q=.2*(t1-t0)
        s=y[int((t0+q)*sr):int((t1-q)*sr)]; out.append(round(10*np.log10(np.mean(s**2)),1))
    P=None
    return out
pat=[(50,1.0),(52,.25),(50,.25),(52,.25),(50,1.0),(52,.25),(50,.25),(52,1.0)]
for txt in ['la la la la la la la la', 'a[AA1] a[AA1] a[AA1] a[AA1] a[AA1] a[AA1] a[AA1] a[AA1]']:
    r=lv(txt,pat); print(txt[:12], r)
