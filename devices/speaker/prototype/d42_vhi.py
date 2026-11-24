import os,sys,glob,numpy as np
sys.path.insert(0,'/home/claude/speaker/devices/speaker/prototype'); os.environ.setdefault('SUITE_SET','3')
from scipy.io import wavfile
from scipy.signal import welch
B=[(0,1000),(1000,2000),(2000,4000),(4000,6000),(6000,8000),(8000,11000),(11000,16000)]
def bands(s,sr):
    f,P=welch(s,sr,nperseg=1024); df=f[1]-f[0]; tot=P.sum()*df
    return [10*np.log10(P[(f>=a)&(f<b)].sum()*df/tot+1e-20) for a,b in B]
V=set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
def nus():
    import atlas as AT; R=[]
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
        sr,x=wavfile.read('/home/claude/data/nus_wav/'+os.path.basename(lab)[:-4]+'.wav'); x=x.astype(float); x=x.mean(1) if x.ndim>1 else x
        for l in open(lab):
            if not l.strip(): continue
            a,b,p=l.split(); a=float(a); b=float(b)
            if p in V and b-a>0.2:
                s=x[int((a+.3*(b-a))*sr):int((a+.7*(b-a))*sr)]
                if len(s)>1024: R.append(bands(s,sr))
    return np.array(R)
def ours(tag):
    import lyrics as LY, score as SC, asr_suite as S; R=[]
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav'%tag)):
        k=os.path.basename(fn)[:-4]; sr,x=wavfile.read(fn); x=x.astype(float)
        T,N=S.SUITE[k]; notes,vt,ev,Tend=SC.timeline(LY.parse(T,N)); last=-1
        for tv,v in vt:
            if tv<last: continue
            b=min([e[2] for e in ev if e[2]>tv+0.02]+[Tend]); last=b
            if b-tv>0.2:
                s=x[int((tv+.3*(b-tv))*sr):int((tv+.7*(b-tv))*sr)]
                if len(s)>1024: R.append(bands(s,sr))
    return np.array(R)
R=nus() if sys.argv[1]=='nus' else ours(sys.argv[1])
print(sys.argv[1], len(R), ' '.join('%d-%d:%.1f'%(a//1000,b//1000,m) for (a,b),m in zip(B,np.median(R,0))))
