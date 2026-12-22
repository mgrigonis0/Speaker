"""wd1: the hiss's spectrum by sound: band levels (dB re the hiss's total) at the hiss's strongest 25 ms. fric.py TAG ..."""
import sys, os, glob, re, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'lr8'))
import newlines as NL, devlines as DL; DL.LINES.update(DL.CHECK); L = {**NL.LINES, **DL.LINES}
from align_local import AL
import lyrics as LY
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
B = [1000, 1600, 2200, 3000, 4000, 5500, 7500, 11000]
def spec(y, sr, a, b):
    z = y[int(max(0, a - .03) * sr):int((b + .03) * sr)]; n = int(.025 * sr)
    if len(z) < 2 * n: return None
    h = sosfilt(butter(4, [1500, 11000], 'band', fs=sr, output='sos'), z); e = [(h[i:i + n] ** 2).sum() for i in range(0, len(z) - n, n // 4)]; i = int(np.argmax(e)) * (n // 4)
    S = np.abs(np.fft.rfft(z[i:i + n] * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / sr); v = np.array([S[(f >= l) & (f < u)].sum() for l, u in zip(B, B[1:])]); return 10 * np.log10(v / v.sum())
def show(n, R):
    for p, r in sorted(R.items()):
        r = [x for x in r if x is not None]
        if len(r) > 1: print('%-12s %-3s n %2d ' % (n, p, len(r)), ' '.join('%5.0f' % x for x in np.median(r, 0)), flush=True)
if __name__ == '__main__':
    print(' ' * 22, ' '.join('%5.1f' % (b / 1000) for b in B[:-1]), 'kHz up to 11')
    for t in sys.argv[1:]:
        for sx in ('male', 'female'):
            R = {}
            for f in glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (t, sx)):
                k = os.path.basename(f)[:-4].split('_')[1]
                if k not in L: continue
                sr, y = wavfile.read(f); y = y / 32768; ph = [re.sub(r'\d', '', p) for w in L[k].split() for p in LY.pron(w)]
                for p, a, b, _ in AL.align(resample_poly(y, 16000, sr), ph) or []:
                    if p in ('S', 'SH', 'CH', 'JH'): R.setdefault(p, []).append(spec(y, sr, a, b))
            show(t + ' ' + sx[:4], R)
