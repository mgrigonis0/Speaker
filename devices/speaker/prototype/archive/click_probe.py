"""Broadband click probe (R29, 2026-11-08). click_count.py misses single-frame clicks that spread over the whole spectrum:
here a click = a 2 ms frame (R29: 0.5 ms resolved the voice pulses and fired on every period) whose 6-20 kHz level is > TH dB over the median of the +-25 ms around it (and > -65 dB re full
scale), merged within 2 ms. Reports count and times. Usage (prototype/): python3 click_probe.py file.wav [...] [--th 12]"""
import sys, numpy as np
from scipy.signal import butter, sosfilt
import m4_consonant_reference as M4
FR = 0.002
def clicks(path, th=12.0):
    sr, x = M4.read_wav(path)
    hp = sosfilt(butter(4, 6000, 'highpass', fs=sr, output='sos'), x)
    n = int(FR * sr); k = len(hp) // n
    e = 20 * np.log10(np.sqrt(np.mean(hp[:k * n].reshape(k, n) ** 2, 1)) + 1e-9)
    w = int(.025 / FR)
    med = np.array([np.median(e[max(0, i - w):i + w + 1]) for i in range(k)])
    idx = np.nonzero((e - med > th) & (e > -65))[0]
    g = []
    for i in idx:
        if g and i - g[-1][-1] <= int(.002 / FR): g[-1].append(i)
        else: g.append([i])
    return [(gg[0] * FR, float(np.max(e[gg] - med[gg]))) for gg in g], len(x) / sr
if __name__ == '__main__':
    th = float(sys.argv[sys.argv.index('--th') + 1]) if '--th' in sys.argv else 12.0
    for p in [a for a in sys.argv[1:] if a.endswith('.wav')]:
        c, dur = clicks(p, th)
        print('%-40s %3d clicks in %.2f s (%.1f /s)  %s' % (p.split('/')[-1], len(c), dur, len(c) / dur, [round(t, 2) for t, _ in c][:40]))
