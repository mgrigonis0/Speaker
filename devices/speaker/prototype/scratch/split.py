import sys; sys.path.insert(0,'.')
import os, glob, numpy as np, atlas as AT, human_bench as HB, nasal_probe as NP
from scipy.signal import welch
B=NP.B
def bl(x,sr,a,b):
    y=x[int(a*sr):int(b*sr)]
    if len(y)<512: y=np.concatenate([y,np.zeros(512-len(y))])
    f,P=welch(y,sr,nperseg=512); return np.array([10*np.log10(P[(f>=lo)&(f<hi)].mean()+1e-20) for lo,hi in B])
R={}
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB,'*_sing_*.txt'))):
    name=os.path.basename(f)[:-4]
    if name.split('_')[0] not in AT.MEN or not os.path.exists(os.path.join(HB.NUS_WAV,name+'.wav')): continue
    sr,x=HB.read_wav(os.path.join(HB.NUS_WAV,name+'.wav'))
    seg=[s for s in HB.labels(name) if s[2] not in ('sil','sp')]
    for i in range(len(seg)-1):
        a,b,p=seg[i]; nx=seg[i+1]
        if p in ('m','n') and nx[2] in ('aa','iy','uw','ao','ih','ae') and b-a>0.04:
            m=bl(x,sr,a+0.2*(b-a),b-0.2*(b-a)); v=bl(x,sr,nx[0]+0.3*(nx[1]-nx[0]),nx[1]-0.3*(nx[1]-nx[0]))
            R.setdefault(nx[2],[]).append((m-v, v-v[0]))
for k,L in R.items():
    print('men next %-3s n %3d murmur re vowel %s   vowel shape (re its lows) %s'%(k,len(L),np.round(np.median([a for a,b in L],0),1),np.round(np.median([b for a,b in L],0),1)))
for v in ('aa','iy','uw'):
    seg=AT.vcv(v,'m',AT.load_refs()['m']['dur']); off=HB.LEAD-seg[0][0]
    sr,x=HB.read_wav('../renders/atlas/%s_m_%s_np1.wav'%(v,v))
    a,b=seg[1][0]+off,seg[1][1]+off; c,d=seg[2][0]+off,seg[2][1]+off
    m=bl(x,sr,a+0.2*(b-a),b-0.2*(b-a)); vv=bl(x,sr,c+0.3*(d-c),d-0.3*(d-c))
    print('ours next %-3s murmur re vowel %s   vowel shape %s   murmur shape %s'%(v,np.round(m-vv,1),np.round(vv-vv[0],1),np.round(m-m[0],1)))
