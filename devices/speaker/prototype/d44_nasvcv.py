"""d44: F2 at 90 / 95 % of a sung vowel before n / m in our V-C-V (aa / iy / uw), under the environment (velum settings).
    SPEAKER_VPMARGIN=0.3 python3 d44_nasvcv.py"""
import os, sys, numpy as np, parselmouth
sys.path.insert(0,'/home/claude/speaker/devices/speaker/prototype'); os.environ.setdefault('SUITE_SET','3')
import line_probe as LP, score as SC, lyrics as LY
out=[]
for v,V in (('iy','IY1'),('uw','UW1'),('aa','AA1')):
    for c,C in (('n','N'),('m','M')):
        txt='a[%s] c[%s %s]'%(V,C,V); N=[(50,0.5),(50,0.5)]
        y,fs,art=LP.render_ours(txt,N); y=np.asarray(y,float)
        notes,vt,ev,Te=SC.timeline(LY.parse(txt,N)); e=sorted(ev,key=lambda e:e[2])[0]; a=vt[0][0]; b=e[2]
        fm=parselmouth.Sound(y/np.abs(y).max(),fs).to_formant_burg(0.005,5,5000)
        f=lambda q: fm.get_value_at_time(2,a+q*(b-a))
        out.append('%s_%s %+.0f/%+.0f'%(v,c,f(0.9)-f(0.5),f(0.95)-f(0.5)))
print(os.environ.get('TAGX'),' '.join(out))
