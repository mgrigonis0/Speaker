"""lr7: spectrograms, a real woman vs ours on her notes (the Row start line), 0-8 kHz, 60 dB range."""
import sys, json, numpy as np, soundfile as sf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import resample_poly, spectrogram
ks = [int(k) for k in sys.argv[1:]] or [1, 4]
fig, ax = plt.subplots(len(ks), 2, figsize=(14, 3.2 * len(ks)), sharey=True)
for r, k in enumerate(ks):
    for c, (lab, jf) in enumerate((('real woman %d' % k, '/home/claude/data/d105/vs_female%d_straight.json' % k), ('ours, her notes', '/home/claude/data/d108_lr7/ours_female%d.json' % k))):
        d = json.load(open(jf)); ph = [q for p in d['phrases'] for q in p['ph']]
        y, sr = sf.read(d['take']['f']); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, 24000, sr)
        a, b = int(max(0, ph[0][2] - 0.1) * 24000), int(min(len(y) / 24000, ph[0][2] + 4.5) * 24000)
        f, t, S = spectrogram(y[a:b], 24000, nperseg=1024, noverlap=896); L = 10 * np.log10(S + 1e-20); L -= L.max()
        A = ax[r, c]; A.pcolormesh(t, f, L, vmin=-60, vmax=0, cmap='magma', shading='auto'); A.set_ylim(0, 8000); A.set_title(lab, loc='left', fontsize=10)
        A.set_xlabel('time (s)'); A.set_ylabel('Hz') if c == 0 else None
plt.tight_layout(); plt.savefig('fig_spec.png', dpi=110)
