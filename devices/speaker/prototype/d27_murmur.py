"""D27: final m vs n murmur by bands (dB re the murmur's total 0.1-4 kHz, middle 60 %), men spoken (bench words) vs ours
(bench renders TAG).  python3 d27_murmur.py TAG"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, d27_bench as DB
from scipy.io import wavfile
B = [(100, 350), (350, 700), (700, 1100), (1100, 1600), (1600, 2400), (2400, 4000)]
def bands(x, sr, a, b):
    s = np.asarray(x[int((a + 0.2 * (b - a)) * sr):int((b - 0.2 * (b - a)) * sr)], float)
    if len(s) < 200: return None
    P = np.abs(np.fft.rfft(s * np.hanning(len(s)), 16384)) ** 2; f = np.fft.rfftfreq(16384, 1 / sr)
    tot = P[(f > 100) & (f < 4000)].sum(); return [10 * np.log10(P[(f >= lo) & (f < hi)].sum() / tot) for lo, hi in B]
tag = sys.argv[1]
for grp, words in (('m', ('home', 'time', 'dream', 'stream')), ('n', ('moon', 'rain', 'sun', 'down', 'mine', 'wine'))):
    M, O = [], []
    for w in words:
        for tok in refs.find(w, mode='spoken')[:15]:
            ph = tok['phones']
            if ph[-1][2] != grp: continue
            x, sr, t0 = refs.load(tok, pad=0.1); r = bands(x, sr, ph[-1][0] - t0, ph[-1][1] - t0)
            if r: M.append(r)
        import score as SC, lyrics as LY, v2
        art = SC.build(LY.parse(w, DB.notes_for(w)), v2.CPS); ph, seq = DB.our_phones(w, art)
        sr, x = wavfile.read(os.path.join(HERE, '..', 'renders', 'd27', '%s_%s.wav' % (w, tag)))
        r = bands(x.astype(float), sr, ph[-1][0], ph[-1][1] + 0.1)
        if r: O.append(r)
    print('%s men  %s' % (grp, np.round(np.median(M, 0), 1).tolist()))
    print('%s ours %s' % (grp, np.round(np.median(O, 0), 1).tolist()))
print('bands', B)
