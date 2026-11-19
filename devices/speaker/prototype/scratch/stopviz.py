import sys, os, json; sys.path.insert(0,'.')
import numpy as np, human_bench as HB, bench as BE
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import stft
tag=sys.argv[1]; items=[]
for name, idx in BE.FAST:
    fn=os.path.join(HB.REN,'hb_%s_p%02d_%s'%(name,idx,tag)); J=json.load(open(fn+'.json'))
    seg=[(a+J['off'],b+J['off'],p) for a,b,p in J['seg']]
    for i,(a,b,p) in enumerate(seg[:-1]):
        if p in ('k','t','p') and seg[i+1][2] in HB.VOWELS: items.append((fn,os.path.join(HB.REN,'hb_%s_p%02d_man.wav'%(name,idx)),a,b,p))
fig,ax=plt.subplots(2,len(items),figsize=(3*len(items),7))
for j,(fo,fm,a,b,p) in enumerate(items):
    for i,f in enumerate((fo+'.wav',fm)):
        sr,x=HB.read_wav(f); y=x[int((a-0.03)*sr):int((b+0.08)*sr)]
        fr,t,Z=stft(y,sr,nperseg=256,noverlap=224); D=20*np.log10(np.abs(Z)+1e-9); D-=D.max()
        ax[i,j].imshow(D[fr<11000],origin='lower',aspect='auto',extent=[0,len(y)/sr*1000,0,11000],vmin=-70,vmax=0,cmap='magma')
        ax[i,j].axvline((b-a+0.03)*1000,color='w',lw=0.6); ax[i,j].set_title('%s %s'%('OURS' if i==0 else 'MAN',p),fontsize=9)
plt.tight_layout(); plt.savefig('../research/runs/d24/stops_bench_%s.png'%tag,dpi=60)
