import numpy as np, sys, click_probe2 as K, v2
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
def rd(p):
    fs,x=wavfile.read(p); return x.astype(float), fs
def hfv(p):
    x,fs=rd(p); tot=sosfilt(butter(4,[100,5000],'band',fs=fs,output='sos'),x); h=sosfilt(butter(4,[4000,12000],'band',fs=fs,output='sos'),x)
    n=int(.01*fs); m=len(x)//n; e=lambda y:10*np.log10(np.mean(y[:m*n].reshape(m,n)**2,1)+1e-12)
    E=e(tot); H=e(h); ref=np.percentile(E,95); v=E>ref-15; return np.median((H-ref)[v])
def dips(p):
    x,fs=rd(p); x=sosfilt(butter(4,[100,5000],'band',fs=fs,output='sos'),x)
    h=int(0.005*fs); n=len(x)//h; v=10*np.log10(np.mean(x[:n*h].reshape(n,h)**2,1)+1e-30); v-=np.percentile(v,95); t=np.arange(n)*.005
    out=[]
    for a,b,lab in ((0.25,0.40,'g'),(1.98,2.13,'n-d-dh'),(2.30,2.50,'k')):
        w=(t>=a)&(t<b); out.append('%s %.0f'%(lab,v[w].min()))
    return ' '.join(out)
for tag in sys.argv[1:]:
    p='../renders/v2_moon_%s.wav'%tag; c,d=K.clicks(p)
    x,fs=rd(p); f=[v2.f0_of(x[int(t*fs):int((t+.08)*fs)],fs) for t in (0.4,1.2,2.2,3.0)]
    print('%-8s clicks %.2f /s %s | HF %.1f dB | dips %s | F0 %s'%(tag,len(c)/d,[(round(a,2),round(b)) for a,b in c],hfv(p),dips(p),[round(z) for z in f]))
