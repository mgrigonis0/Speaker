"""R31 (2026-11-08): click rate per band (2 ms frames, > 12 dB over the +-25 ms median, within 50 dB of the file max) for ours,
our plan through VTL physics, VTL own plan, VocalSet singers. Usage (prototype/): python3 click_bands.py (decode the VTL mp3s to /tmp/dec first)."""
import sys, glob, numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0,'.')
import m4_consonant_reference as M4
def clicks(path, lo, hi, th=12, FR=0.002):
    sr,x=M4.read_wav(path)
    hi=min(hi, 0.45*sr)
    y=sosfilt(butter(4,[lo,hi],'bandpass',fs=sr,output='sos'),x)
    n=int(FR*sr); k=len(y)//n
    e=20*np.log10(np.sqrt(np.mean(y[:k*n].reshape(k,n)**2,1))+1e-9)
    w=int(.025/FR); med=np.array([np.median(e[max(0,i-w):i+w+1]) for i in range(k)])
    idx=np.nonzero((e-med>th)&(e>e.max()-50))[0]
    g=[]
    for i in idx:
        if g and i-g[-1][-1]<=1: g[-1].append(i)
        else: g.append([i])
    return [gg[0]*FR for gg in g], len(x)/sr
files={'ours i2vpc':'../renders/sc_i2vpc_moon.wav','ours i2end':'../renders/sc_i2end_moon.wav',
 'VTL phys+our plan':'/tmp/dec/vtlplan_moon_rs.wav','VTL own plan':'/tmp/dec/vtlown_moon.wav'}
sing=sorted(glob.glob('refs/vocalset/**/*.wav',recursive=True))[:6]
for lo,hi in [(6000,20000),(2000,8000),(500,4000)]:
    print('band %d-%d Hz'%(lo,hi))
    for k,p in files.items():
        c,d=clicks(p,lo,hi); print('   %-20s %5.1f /s'%(k,len(c)/d))
    r=[]
    for p in sing:
        c,d=clicks(p,lo,hi); r.append(len(c)/d)
    print('   %-20s %5.1f /s (n=%d, max %.1f)'%('VocalSet singers',np.median(r),len(r),max(r)))
