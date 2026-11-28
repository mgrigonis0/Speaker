"""d52: a vowel + coda l before a consonant (V l C): the l's share of V + l, by the rhyme's length (V + l), sung men.
    python3 d52_codal.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax'.split())
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        q = u['phones']
        for i in range(len(q) - 2):
            if q[i][2] in V and q[i + 1][2] == 'l' and q[i + 2][2] not in V and q[i + 2][2] not in ('sil', 'sp', 'l'):
                v = q[i][1] - q[i][0]; l = q[i + 1][1] - q[i + 1][0]
                R.append(dict(src=src, v=q[i][2], rhyme=v + l, l=l, share=l / (v + l)))
d = pd.DataFrame(R); d['bin'] = pd.cut(d.rhyme, [0, 0.2, 0.3, 0.45, 0.7, 5])
print(d.groupby(['src', 'bin']).agg(n=('l', 'size'), l=('l', 'median'), share=('share', 'median')).round(3).dropna().to_string())
print(d[d.src.str.startswith('ours')].round(3).to_string())
