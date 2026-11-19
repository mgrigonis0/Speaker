import sys; sys.path.insert(0,'.')
import numpy as np, atlas as AT, score as SC, human_bench as HB, v2
from scipy.signal import welch
B=((60,500),(500,1000),(1000,2000),(2000,3000),(3000,5000))
c=sys.argv[1]; seg=AT.vcv('aa',c,0.12)
real=SC.timeline; SC.timeline=lambda sylls,P0=5.7: HB.timeline_from(seg)
art=SC.build([],v2.CPS); SC.timeline=real
cps=v2.CPS; nf=len(art['lens']); A=np.array(art['aopen'],float); N=int(nf/cps*v2.FS)
y,ug,ag=v2.synth(A,np.asarray(art['lens']),np.asarray(art['vp']),np.asarray(art['addu']),np.full(nf,AT.F0),SC.breath(np.full(nf,AT.F0),cps,N),teeth=art['teeth'],holds=[])
y=np.asarray(y,float); ug=np.asarray(ug,float); off=HB.LEAD-seg[0][0]
print('seg',[(round(a+off,3),round(b+off,3),p) for a,b,p in seg])
def bl(x,sr,a,b):
    s=x[int(a*sr):int(b*sr)]; f,P=welch(s,sr,nperseg=min(len(s),1024)); return np.array([10*np.log10(P[(f>=lo)&(f<hi)].mean()) for lo,hi in B])
v0=off+seg[2][0]+0.3*(seg[2][1]-seg[2][0]); v1=off+seg[2][1]-0.3*(seg[2][1]-seg[2][0])
rv=bl(y,44100,v0,v1); gv=bl(ug,v2.FS,v0,v1)
for t in np.arange(off+seg[1][0]-0.04, off+seg[1][1]+0.04, 0.02):
    i=int(t*cps); mn=A[i].min(); 
    print('%.3f minA %.4f vp %.2f  sound %s  flow %s'%(t,mn,art['vp'][i],np.round(bl(y,44100,t,t+0.02)-rv,1),np.round(bl(ug,v2.FS,t,t+0.02)-gv,1)))
