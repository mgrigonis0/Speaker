"""Click counter (2026-11-04): strong HF impulses (> 3 kHz, 1 ms frames > 18 dB over the local median, > -55 dB), loudness
steps > 10 dB / 5 ms, worst sample jump re local rms, for renders/judge_harness_<tag>.wav.
Usage (from prototype/): python3 click_count.py TAG [TAG ...]"""
import numpy as np, sys, json
from scipy.signal import butter, sosfilt
import m4_consonant_reference as M4
REN='../renders'
def count(tag):
    sr,x=M4.read_wav(tag if tag.endswith('.wav') else REN+'/judge_harness_%s.wav'%tag)
    hp=sosfilt(butter(4,3000,'highpass',fs=sr,output='sos'),x)
    n=int(.001*sr); k=len(hp)//n
    e=20*np.log10(np.sqrt(np.mean(hp[:k*n].reshape(k,n)**2,1))+1e-9)
    med=np.array([np.median(e[max(0,i-15):i+16]) for i in range(k)])
    strong=np.nonzero((e-med>18)&(e>-55))[0]
    g=[]
    for i in strong:
        if g and i-g[-1][-1]<=3: g[-1].append(i)
        else: g.append([i])
    # envelope steps
    n2=int(.010*sr); idx=np.arange(0,len(x)-n2,int(.005*sr))
    env=20*np.log10(np.array([np.sqrt(np.mean(x[i:i+n2]**2)) for i in idx])+1e-9); act=env>(env.max()-45)
    d=np.diff(env)[act[1:]&act[:-1]]
    big=max((np.abs(np.diff(x))[i]/np.sqrt(np.mean(x[max(0,i-2000):i+2000]**2))) for i in np.argsort(np.abs(np.diff(x)))[-3:])
    print('%-8s strong HF impulses (>18 dB over local, >-55 dB): %3d | loudness steps >10 dB/5ms: %2d  max %.1f | sample-jump x%.0f local rms | peak %.2f rms %.3f'%(tag,len(g),(np.abs(d)>10).sum(),np.abs(d).max(),big,np.abs(x).max(),np.sqrt(np.mean(x**2))))
    return [g_[0]/1000 for g_ in g]
for t in sys.argv[1:]:
    c=count(t)
    if t.startswith('cps'): print('   times:',[round(v,3) for v in c][:30])
