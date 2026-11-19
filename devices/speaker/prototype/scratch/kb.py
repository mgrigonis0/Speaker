import sys, glob, os; sys.path.insert(0,'.')
import numpy as np, human_bench as HB, atlas as AT, lines as LN, lyrics as LY, score as SC, v2
from scipy.signal import welch
B=((500,1000),(1000,2000),(2000,4000),(4000,8000))
def bl(x,sr):
    if len(x)<256: x=np.r_[x,np.zeros(256-len(x))]
    f,P=welch(x*np.hanning(len(x)),sr,nperseg=len(x)); e=np.array([P[(f>=a)&(f<b)].sum() for a,b in B]); return 10*np.log10(e/e.sum())
R=[]
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB,'*_sing_*.txt'))):
    name=os.path.basename(f)[:-4]
    if name.split('_')[0] not in AT.MEN: continue
    seg=HB.labels(name); x=None
    for i in range(len(seg)-1):
        a,b,p=seg[i]
        if p=='k' and seg[i+1][2] in ('ow','aa','ao','ah','uw','aw'):
            if x is None: sr,x=HB.read_wav(os.path.join(HB.NUS_WAV,name+'.wav'))
            R.append(bl(x[int((b-0.004)*sr):int((b+0.020)*sr)],sr))
print('men k before back vowels (n %d), share of burst energy in 0.5-1/1-2/2-4/4-8 kHz (dB):'%len(R),np.round(np.median(R,0),1))
art=SC.build(LY.parse(*LN.LINES['moon']),v2.CPS); k=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]
for tag in ('1_now','6_nvn'):
    fn='../renders/d22/moon_6_nvn.wav' if tag=='6_nvn' else '../renders/d21/moon_5_exp3.wav'
    sr,x=HB.read_wav(fn); print('ours',tag,'k release:',np.round(bl(x[int((k[1]-0.004)*sr):int((k[1]+0.020)*sr)],sr),1))
