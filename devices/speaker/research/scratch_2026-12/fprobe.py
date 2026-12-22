import sys, os; sys.path.insert(0,'.'); import cfg, voice, numpy as np
from scipy.signal import butter, sosfilt
y,sr,a,M=voice.sing(os.environ.get('W','life is'),[(55,0.6),(55,0.6)]); y=np.asarray(y,float)
h=sosfilt(butter(4,[2000,8000],'band',fs=sr,output='sos'),y); l=sosfilt(butter(4,[500,4000],'band',fs=sr,output='sos'),y)
e=lambda x,a,b: 10*np.log10(np.mean(x[int(a*sr):int(b*sr)]**2)+1e-20)
print(os.environ.get('TAG'), 'f 2-8k %.1f  vowel 0.5-4k %.1f  diff %.1f' % (e(h,0.68,0.80), e(l,0.2,0.5), e(h,0.68,0.80)-e(l,0.2,0.5)))
