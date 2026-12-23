"""wd1: every sound's errors for a tag, worst first by count. confus.py TAG"""
import sys, os, glob, io, contextlib, collections
A = sys.argv[1:]; sys.argv = ['phones.py', '/nonexistent/*']
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
import asr
from scipy.io import wavfile
for sex in ('male', 'female'):
    T = collections.defaultdict(list)
    for t in A:
        for f in glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (t, sex)):
            k = os.path.basename(f)[:-4].split('_')[1]; sr, y = wavfile.read(f); tx = PH.ALL[k] if k in PH.ALL else None
            if tx is None: continue
            for p, s in PH.match(PH.ph_of(tx), PH.read(y, sr)): T[p].append(None if PH.ok(p, s) else s)
    print(sex, '; '.join('%s %d/%d>%s' % (p, sum(x is None for x in v), len(v), ' '.join('%s%d' % q for q in collections.Counter(x for x in v if x).most_common(4))) for p, v in sorted(T.items(), key=lambda q: -sum(x is not None for x in q[1])) if (p in PH.VO) == bool(os.environ.get("VOW"))))
