"""d29: every w in the check lines: F1-F3 at the w, level re its vowel (d26_glide.meas), and the vowel after it.
python3 d29_wall.py TAG [TAG ...]   (renders/d29/{coat,wr,sw,sells}_TAG.wav, events from the default plan timing)"""
import os, sys
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lines as LN, lyrics as LY, score as SC, v2, d28_sw as D, d26_glide as G
from d26_glide import meas
L = {'sw': D.LINES['sw'], 'sells': LN.LINES['sells'], 'coat': G.LINES['coat'], 'wr': G.LINES['wr']}
for tag in sys.argv[1:]:
    out = []
    for n, (T, N) in L.items():
        fn = os.path.join(HERE, '..', 'renders', 'd29', '%s_%s.wav' % (n, tag))
        if not os.path.exists(fn): continue
        sr, x = wavfile.read(fn); x = x.astype(float)
        ev = SC.build(LY.parse(T, N), v2.CPS)['events']
        for i, e in enumerate(ev):
            if e[1].lower() != 'w': continue
            vb = ev[i + 1][2] if i + 1 < len(ev) else e[3] + 0.3
            m = meas(x, sr, e[2] - 0.03, e[3] + 0.03, e[3] + 0.04, vb, 'w')
            out.append('%s %.2f F %s lvl %5.1f' % (n, e[2], np.round(m[:3]).astype(int), m[6]))
    print(tag); print('   ' + '\n   '.join(out))
