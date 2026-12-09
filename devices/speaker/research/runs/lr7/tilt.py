"""lr7: per vowel of the start line, the 2.5-4.5 kHz level re 0-1 kHz (dB) in the vowel's middle half; real woman vs
ours on her notes, paired by singer; median over the 9.
    python3 -I tilt.py TAG"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000; N = 1024
def tilt(jf, nv=10):
    d = json.load(open(jf)); ph = [q for p in d['phrases'] for q in p['ph']]
    y, sr = sf.read(d['take']['f']); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, FS, sr)
    fr = np.fft.rfftfreq(N, 1 / FS); out = []
    for q in [q for q in ph if q[0] in VOW][:nv]:
        a, b = q[2] + (q[3] - q[2]) / 4, q[3] - (q[3] - q[2]) / 4; P = np.zeros(N // 2 + 1)
        for s in range(int(a * FS), max(int(a * FS) + 1, int(b * FS) - N), N // 4): P += np.abs(np.fft.rfft(y[s:s + N] * np.hanning(len(y[s:s + N])), N)) ** 2
        out.append((q[0], 10 * np.log10(P[(fr > 2500) & (fr < 4500)].sum() / P[fr < 1000].sum())))
    return out
R, O = [], []
for k in range(1, 10):
    dr = '/home/claude/data/d105/vs_female%d_straight.json' % k
    if not json.load(open(dr))['phrases']: continue
    R.append(tilt(dr)); O.append(tilt('/home/claude/data/d108_%s/ours_female%d.json' % (sys.argv[1], k)))
words = 'row row row your boat gen ly down the stream'.split()
for i in range(10):
    r = np.median([x[i][1] for x in R]); o = np.median([x[i][1] for x in O]); lo = sum(x[i][1] < y[i][1] for x, y in zip(O, R))
    print('%-7s %-3s real %6.1f  ours %6.1f  diff %+5.1f  ours lower for %d of %d' % (words[i], R[0][i][0], r, o, o - r, lo, len(R)))
