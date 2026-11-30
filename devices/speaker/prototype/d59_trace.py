"""d59: the tongue's narrowest area through each closure -> fricative join of a line, and the 2-8 kHz level (s re vowel).
    [SPEAKER_CLOSFRIC=1] python3 d59_trace.py   (the sw line)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import voice
from scipy.signal import butter, sosfiltfilt
LINES = {'sw': ('sweet swans swim in sweet wine', [(50, .6), (52, .6), (53, .6), (52, .35), (50, .6), (48, 1.0)])}
ln = sys.argv[1] if len(sys.argv) > 1 else 'sw'
y, sr, art, M = voice.sing(*LINES[ln]); y = np.asarray(y, float); A = np.asarray(art['areas'])
hb = sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), y)
lev = lambda t0, t1: 10 * np.log10(np.mean(hb[int(t0 * sr):int(t1 * sr)] ** 2) + 1e-14)
ev = art['events']
for e0, e1 in zip(ev, ev[1:]):
    if e0[0] in ('stop', 'nasal') and e1[0] == 'fric' and abs(e0[3] - e1[2]) < 0.005:
        a, b = e1[2], e1[3]; m = [A[i, 10:].min() for i in range(int(round(a / 0.01)), int(round(b / 0.01)))]
        print('%s>%s at %.2f (%3.0f ms): shut %d / %d frames, hiss 2-8k %.1f dB  minA %s' % (e0[1], e1[1], a, (b - a) * 1000,
              sum(x < 0.01 for x in m), len(m), lev(a, b), ' '.join('%.3f' % x for x in m)))
