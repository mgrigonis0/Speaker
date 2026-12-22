"""wd1: ch / j as an event: over the pair's span, every 2.5 ms, the level 0.1-1 kHz and 2.5-9 kHz re the line's loud vowels; prints the hiss's
rise time (10-90 % in dB over its last 20 dB), the hole before it (depth below the hiss, length under -20 dB), what follows. affr.py TAG.."""
import sys, os, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A, sys.argv = sys.argv[1:], ['x', '/nonexistent/*']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfiltfilt
def ev(y, sr, a, b):
    n = int(.0025 * sr); lv = lambda lo, hi: 10 * np.log10(np.convolve(sosfiltfilt(butter(3, [lo, hi], 'band', fs=sr, output='sos'), y) ** 2, np.ones(2 * n) / (2 * n), 'same')[::n] + 1e-10)
    H, L = lv(2500, 9000), lv(100, 1000); ref = np.percentile(L, 90); i, j = int((a - .06) / .0025), int((b + .02) / .0025); h, l = H[max(i, 0):j] - ref, L[max(i, 0):j] - ref
    if len(h) < 20: return None
    k = int(np.argmax(np.convolve(h, np.ones(8) / 8, 'same')[8:])) + 8; pk = h[max(0, k - 4):k + 4].mean(); m = max(0, k - 48) + int(np.argmin(h[max(0, k - 48):k + 1])); s = h[m:k + 1]
    up = [np.argmax(s > pk - 20 + q) for q in (2, 17)]
    return pk, pk - h[m], (h[max(0, k - 60):k] < pk - 20).sum() * 2.5, (up[1] - up[0]) * 2.5, l[max(0, m - 6):m + 6].mean()
def show(n, R): R = [r for r in R if r]; print('%-12s n %2d hiss %5.1f dB | hole %4.1f dB deep, %3.0f ms | rise %3.0f ms | low band in the hole %5.1f dB' % ((n, len(R)) + tuple(np.median(R, 0))), flush=True)
for t in A:
    for sx in ('male', 'female'):
        for q in ('CH', 'JH'):
            R = []
            for f in glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (t, sx)):
                k = os.path.basename(f)[:-4].split('_')[1]; ph = PH.ph_of(PH.ALL[k])
                if q not in ph: continue
                sr, y = wavfile.read(f); y = y / 32768; R += [ev(y, sr, a, b) for p, a, b, _ in PH.AL.align(resample_poly(y, 16000, sr), ph) if p == q]
            show('%s %s %s' % (t, sx[0], q), R)
for sx in ('male', 'female'):
    R = []
    for j in glob.glob('/home/claude/data/d105/vs_%s*_straight.json' % sx):
        d = json.load(open(j)); sr, y = wavfile.read(d['take']['f']); y = y / 32768; R += [ev(y, sr, q[2], q[3]) for q in d['phrases'][0]['ph'] if q[0] == 'JH']
    show('real %s JH' % sx[0], R)
