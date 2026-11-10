"""R33 (2026-11-08): click probe that ignores ordinary voice pulses. click_probe.py compares each 2 ms frame of the 6-20 kHz
band with the MEDIAN of +-25 ms; in a clean pulsed voice (ours: little noise between pulses) every glottal-closure frame
sits ~12 dB over the median, so it fired on ordinary vowels. Here the reference is the p90 of the +-25 ms frames (closure
frames are ~30 % of frames at 100-200 Hz, so p90 is a typical closure frame), excluding the frame's own +-2 frames: a click
is a frame > TH dB over the voice's own pulses. Usage: python3 click_probe2.py a.wav [...] [--th 8] [--lo 6000 --hi 20000]"""
import sys, numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, __import__('os').path.dirname(__file__))
import m4_consonant_reference as M4
FR = 0.002
def clicks(path, th=8.0, lo=6000, hi=20000):
    sr, x = M4.read_wav(path)
    y = sosfilt(butter(4, [lo, min(hi, 0.45 * sr)], 'bandpass', fs=sr, output='sos'), x)
    n = int(FR * sr); k = len(y) // n
    e = 20 * np.log10(np.sqrt(np.mean(y[:k * n].reshape(k, n) ** 2, 1)) + 1e-12)
    w = int(.025 / FR); ref = np.empty(k)
    for i in range(k):
        nb = np.r_[e[max(0, i - w):max(0, i - 2)], e[i + 3:i + w + 1]]
        ref[i] = np.percentile(nb, 90) if len(nb) else e[i]
    idx = np.nonzero((e - ref > th) & (e > e.max() - 50))[0]
    g = []
    for i in idx:
        if g and i - g[-1][-1] <= 1: g[-1].append(i)
        else: g.append([i])
    return [(gg[0] * FR, float((e - ref)[gg].max())) for gg in g], len(x) / sr
if __name__ == '__main__':
    a = sys.argv[1:]; th = 8.0
    if '--th' in a: i = a.index('--th'); th = float(a[i + 1]); del a[i:i + 2]
    for p in a:
        c, d = clicks(p, th); print('%-50s %3d clicks  %.2f /s  %s' % (p[-50:], len(c), len(c) / d, ' '.join('%.3f' % t for t, _ in c[:40])))
