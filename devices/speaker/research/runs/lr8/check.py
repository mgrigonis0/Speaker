"""lr8: checks before listening: spectrograms, sample jumps (4-12 kHz energy spikes), Whisper's words. python3 check.py SINGER"""
import sys, os, glob
import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram, butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'prototype'))
import asr, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s = sys.argv[1]; F = sorted(glob.glob('/home/claude/data/lr8/%s_[1-8]_*.wav' % s)); fig, ax = plt.subplots(len(F), 1, figsize=(15, 2.3 * len(F)), sharex=True)
for a, f in zip(ax, F):
    sr, y = wavfile.read(f); y = y / 32768; fr, t, S = spectrogram(y, sr, nperseg=1024, noverlap=800); S = 10 * np.log10(S + 1e-12)
    a.imshow(S[fr < 8000], origin='lower', aspect='auto', extent=[0, t[-1], 0, 8], vmin=S.max() - 75, vmax=S.max(), cmap='magma'); a.set_ylabel(os.path.basename(f)[len(s) + 1:-4], fontsize=8)
    h = sosfilt(butter(4, [4000, 12000], 'band', fs=sr, output='sos'), y); n = 88; e = 10 * np.log10((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-9)
    m = np.array([np.median(e[max(0, i - 10):i + 11]) for i in range(len(e))]); w = asr.transcribe(f)
    print('%-22s peak %.2f rms %.3f spikes>15dB %2d words %5.2f | %s' % (os.path.basename(f), np.abs(y).max(), y.std(), ((e - m > 15) & (e > -65)).sum(), asr.accuracy('row row row your boat gently down the stream', w), w[:90]), flush=True)
plt.tight_layout(); plt.savefig('/tmp/%s_spec.png' % s, dpi=60)
