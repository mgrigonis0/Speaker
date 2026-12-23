"""wd2: where one sound fails: mwhere.py SOUND SEX TAG  lists word, neighbours and what was heard"""
import sys, os, glob, io, contextlib
P, sex, tag = sys.argv[1:4]; sys.argv = ['phones.py', '/nonexistent/*']
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
from scipy.io import wavfile
for f in sorted(glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (tag, sex))):
    k = os.path.basename(f)[:-4].split('_')[1]; tx = PH.ALL[k]; ph = PH.ph_of(tx)
    if P not in ph: continue
    sr, y = wavfile.read(f); m = PH.match(ph, PH.read(y, sr)); W = [w for w in tx.split() for _ in PH.LY.pron(w)]
    print(k, '; '.join('%s[%s_%s]%s' % (W[i], ph[i - 1] if i else '#', ph[i + 1] if i + 1 < len(ph) else '#', 'ok' if PH.ok(p, s) else s) for i, (p, s) in enumerate(m) if p == P))
