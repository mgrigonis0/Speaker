"""D25: find clicks — 1 ms frames where the >3 kHz energy jumps >= 15 dB above the 10 ms before it and falls back within
4 ms (a lone tick, not the start of a noise). Lists time, the plan's phone there, and the jump. python3 d25_clicks.py WAV LINE"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
import lines as LN, lyrics as LY, score as SC, v2
sr, x = wavfile.read(sys.argv[1]); x = x.astype(float)
h = sosfiltfilt(butter(4, 3000, 'high', fs=sr, output='sos'), x); w = int(0.001 * sr)
e = 10 * np.log10(np.add.reduceat(h ** 2, np.arange(0, len(h) - w, w)) + 1e-9)
art = SC.build(LY.parse(*LN.LINES[sys.argv[2]]), v2.CPS)
ev = [(a, b, p) for k, p, a, b, *_ in art['events']] if art.get('events') else []
def ph(t):
    s = [p for a, b, p in ev if a <= t < b]; return ','.join(map(str, s)) or '-'
for i in range(10, len(e) - 5):
    jump = e[i] - np.median(e[i - 10:i])
    if jump >= 15 and e[i] >= e[i + 1] and np.min(e[i + 1:i + 5]) < e[i] - 8:
        print('%.3f s  jump %4.1f dB  level %5.1f  phone %s' % (i / 1000, jump, e[i] - e.max(), ph(i / 1000)))
