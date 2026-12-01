"""d69: low-frequency pops at s (user 20:03: "the Ss now produce some lower frequency pops"). Per voiceless s (>= 60 ms,
quiet in 0.1-1 kHz at its middle), the 20-300 Hz band's level (5 ms frames): its peak within 40 ms of the s's start and
of its end, and its mean in the s's middle third, re the neighbouring vowel's 20-300 Hz level. A pop: a peak at an edge
far above the s's middle. Men sung; singers vs ours.    python3 d69_pop.py [lines:TAG | words:TAG ...]"""
import os, sys, numpy as np, warnings; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import butter, sosfiltfilt
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}


def env(y, h):
    n = len(y) // h; return 10 * np.log10(np.mean(y[:n * h].reshape(n, h) ** 2, 1) + 1e-14)


def measure(src):
    R = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        if not any(p[2] == 's' for p in ph): continue
        try: x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        h = int(0.005 * sr)
        Lo = env(sosfiltfilt(butter(4, [20, 300], 'band', fs=sr, output='sos'), x), h)
        Md = env(sosfiltfilt(butter(4, [100, 1000], 'band', fs=sr, output='sos'), x), h)
        for i, (a, b, p) in enumerate(ph):
            if p != 's' or b - a < 0.06: continue
            nv = [q for q in ph[max(0, i - 2):i + 3] if q[2] in VOW]
            if not nv: continue
            vm = 0.5 * (nv[0][0] + nv[0][1]); iv = int(vm / 0.005)
            ia, ib, im = int(a / 0.005), int(b / 0.005), int(0.5 * (a + b) / 0.005)
            if ib + 8 >= len(Lo) or ia < 8 or iv + 3 >= len(Lo): continue
            if np.mean(Md[im - 2:im + 2]) > np.mean(Md[iv - 3:iv + 3]) - 15: continue
            vl = np.mean(Lo[iv - 3:iv + 3]); mid = np.mean(Lo[im - 2:im + 2]) - vl
            on = np.max(Lo[ia - 8:ia + 8]) - vl; off = np.max(Lo[ib - 8:ib + 8]) - vl
            R.append([on, off, mid])
    return np.array(R)


if __name__ == '__main__':
    for s in ['gt', 'nus'] + sys.argv[1:]:
        R = measure(s)
        print('%-14s n %3d  20-300 Hz re vowel: s start peak %+5.1f  s end peak %+5.1f  s middle %+5.1f  (start - middle %+5.1f)' % (s, len(R), *np.median(R, 0), np.median(R[:, 0] - R[:, 2])))
