"""Stop edges (2026-11-10, after listening session 1): hiss at the closing edge, level in the hold, hiss at the release, ours vs
the man at the same timing, on the R43 bench lines. Matches what the ear names (hiss where it should not be, cuts, missing p / t).
Run from prototype/: python3 stop_edges.py"""
import json, glob, os, numpy as np, human_bench as HB
from scipy.signal import butter, sosfiltfilt
REN=HB.REN
def env(x,sr,lo,hi):
    y=sosfiltfilt(butter(4,[lo,hi],'band',fs=sr,output='sos'),x); return y**2
out={}
for j in sorted(glob.glob(os.path.join(REN,'hb_*_r43.json'))):
    J=json.load(open(j)); fn=os.path.basename(j)[:-5]; HB.ensure_files(fn,J)
    seg=[(a+J['off'],b+J['off'],p) for a,b,p in J['seg']]
    for who,path in (('ours',os.path.join(REN,fn+'.wav')),('man',os.path.join(REN,'hb_%s_p%02d_man.wav'%(J['name'],J['idx'])))):
        sr,x=HB.read_wav(path)
        hf=env(x,sr,3000,8000); lf=env(x,sr,100,5000)
        vv=np.median([np.mean(lf[int(a*sr):int(b*sr)]) for a,b,p in seg if p in HB.VOWELS])
        db=lambda e,a,b: 10*np.log10(np.mean(e[max(0,int(a*sr)):int(b*sr)])/vv+1e-12)
        for k,(a,b,p) in enumerate(seg):
            if p in ('b','d','g','p','t','k') and b-a>=0.04:
                r=out.setdefault(p,{}).setdefault(who,[])
                # hiss at the closing edge (first 15 ms of the stop), in the middle, at the release (last 15 ms + 15 ms after)
                r.append((db(hf,a,a+0.015), db(hf,a+0.015,b-0.015), db(hf,b-0.015,b+0.015),
                          db(lf,a+0.015,b-0.015)))
print('3-8 kHz level re the vowels (dB), median; closing edge | hold | release   and 0.1-5 kHz level in the hold (the "cut")')
for p in ('b','d','g','p','t','k'):
    o=np.array(out[p]['ours']); m=np.array(out[p]['man'])
    print('%-2s n %3d  closing %6.1f (man %6.1f)  hold %6.1f (man %6.1f)  release %6.1f (man %6.1f) | hold level %6.1f (man %6.1f)' % (
        p,len(o),*[v for i in range(4) for v in (np.median(o[:,i]),np.median(m[:,i]))]))
