"""wd1: candidates side by side: phonemes heard right by group (phones.py's reader) and Whisper's words. score.py TAG..."""
import sys, os, glob, io, contextlib
A = sys.argv[1:]; sys.argv = ['phones.py', '/nonexistent/*']
with contextlib.redirect_stdout(io.StringIO()):
    import phones as PH
import numpy as np, asr
from scipy.io import wavfile
G = {'t d': 'T D', 'ch j': 'CH JH', 'th dh': 'TH DH', 's z sh': 'S Z SH ZH', 'n l': 'N L', 'p b k g': 'P B K G', 'other': 'M NG F V HH R W Y'}
print('%-8s %-6s' % ('', ''), ' '.join('%9s' % g for g in G), '    tip   all   words')
for t in A:
    for sex in ('male', 'female'):
        F = sorted(glob.glob('/home/claude/data/wd1%s/%s_*.wav' % ('' if t == 'today' else '_' + t, sex))); D = {}; W = []
        for f in F:
            k = os.path.basename(f)[:-4].split('_')[1]; sr, y = wavfile.read(f); tx = PH.ALL.get(k)
            if tx is None: continue
            for p, s in PH.match(PH.ph_of(tx), PH.read(y, sr)): D.setdefault(p, []).append(PH.ok(p, s))
            W.append(max(0, asr.accuracy(tx, asr.transcribe(f))))
        c = lambda S: [a for p in S.split() for a in D.get(p, [])]
        tip = c('T D CH JH TH DH S Z SH N L'); al = tip + c('P B K G M NG F V HH R W Y')
        print('%-8s %-6s' % (t, sex), ' '.join('%9s' % ('%d/%d' % (sum(c(S)), len(c(S)))) for S in G.values()), '   %3.0f%%  %3.0f%%  %.2f' % (100 * np.mean(tip), 100 * np.mean(al), np.mean(W)), flush=True)
