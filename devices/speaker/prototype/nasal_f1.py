"""D6: F1 / F2 paths across the nasal transitions of the moon line (vowel <-> nasal), and their jumps.
    SPEAKER_PORT_K=0.45 python3 nasal_f1.py"""
import numpy as np, parselmouth, sys
import line_probe as LP, lines as LN
from scipy.io import wavfile
text, notes = LN.LINES['moon']
y, fs, art = LP.render_ours(text, notes)
x = np.asarray(y, float); wavfile.write('/tmp/nf1.wav', 44100, (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
s = parselmouth.Sound('/tmp/nf1.wav'); F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
sy, seg = LP.plan_segments(text, notes)
jumps = []
for i in range(len(seg) - 1):
    a, b, p = seg[i]; c, d, q = seg[i + 1]
    if (p in ('m', 'n') and q not in ('m', 'n')) or (q in ('m', 'n') and p not in ('m', 'n')):
        t = b; ts = np.arange(t - 0.06, t + 0.06, 0.005)
        f1 = np.array([F.get_value_at_time(1, u) for u in ts]); f1 = f1[np.isfinite(f1)]
        # the largest frame-to-frame F1 jump (Hz) and its total travel vs its net change: wobble = travel / |net|
        if len(f1) > 4:
            travel = np.abs(np.diff(f1)).sum(); net = abs(f1[-1] - f1[0]) + 1
            jumps.append((p + '>' + q, round(t, 2), int(np.abs(np.diff(f1)).max()), round(travel / net, 1)))
print('transition, t, largest 5 ms F1 jump (Hz), F1 travel / net change:'); print(jumps)
print('median largest jump %d Hz, median travel/net %.1f' % (np.median([j[2] for j in jumps]), np.median([j[3] for j in jumps])))
