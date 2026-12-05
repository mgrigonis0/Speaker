"""d98: the artifact right after the g of "sing" (user 00:42): the ng -> a join in "would sing a song", both voices.
Prints the plan's events around it and, per 2 ms, the level of 2-8 kHz and the sample-to-sample jump (clicks), from
40 ms before the ng's release to 120 ms after; saves the slice (x4 slowed copy too) for listening.
    V2_BODY=female python3 -I d98_ng.py TAG [shift]"""
import os, sys, json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP
tag = sys.argv[1]; sh = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
notes = [(m - 7 + sh, d) for m, d in [(62, .4), (64, .5), (62, .4), (60, .5), (62, .4)]]
y, fs, art = LP.render_ours('she would sing a song', notes); y = np.nan_to_num(np.asarray(y, float))
ev = [(e[1], round(e[2], 3), round(e[3], 3)) for e in art['events']]
ng = [e for e in ev if e[0] in ('ng', 'NG')]
print('events', [e for e in ev if e[1] > (ng[0][1] - 0.1 if ng else 0)][:8], 'vowel targets', [(round(t, 3), v) for t, v in art['vowel_targets']])
t0 = ng[0][2] if ng else 0.0
hb = sosfiltfilt(butter(4, [2000, 8000], 'band', fs=fs, output='sos'), y); h = int(0.002 * fs); i0 = int((t0 - 0.04) * fs)
ref = np.sqrt(np.mean(y[int(fs * 0.2):] ** 2)) + 1e-12
for k in range(80):
    a = i0 + k * h; seg = y[a:a + h]; hs = hb[a:a + h]
    print('%+5.0f ms  level %5.1f dB  2-8k %5.1f dB  max jump %.4f' % ((a / fs - t0) * 1000, 20 * np.log10(np.sqrt(np.mean(seg ** 2)) / ref + 1e-9),
          20 * np.log10(np.sqrt(np.mean(hs ** 2)) / ref + 1e-9), np.abs(np.diff(seg)).max() / ref))
sl = y[max(0, i0 - int(0.3 * fs)):i0 + int(0.5 * fs)]; sl = sl / np.abs(sl).max() * 0.8
wavfile.write(os.path.join(HERE, 'ng_%s.wav' % tag), int(fs), (sl * 32767).astype(np.int16))
