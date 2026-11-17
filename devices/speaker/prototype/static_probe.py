"""D6: one frozen vowel (the plan's iy of "me", frame 0.85 s of the moon line) for 1.2 s at a constant pitch and breath.
Does the engine itself move its resonances when nothing moves? Spectral peaks 1.5-6 kHz at 0.3 / 0.6 / 0.9 / 1.1 s.
    [switches] python3 static_probe.py tag"""
import sys, numpy as np
import lines as LN, lyrics as LY, score as SC, v2
from scipy.signal import welch, find_peaks
text, notes = LN.LINES['moon']; sy = LY.parse(text, notes); art = SC.build(sy, v2.CPS)
i = int(0.85 * v2.CPS); nf = int(1.3 * v2.CPS)
areas = np.repeat(np.asarray(art['aopen'], float)[i:i + 1], nf, 0); lens = np.full(nf, art['lens'][i])
vp = np.zeros(nf); addu = np.full(nf, np.asarray(art['addu'])[i]); f0 = np.full(nf, 146.8)
N = int(nf / v2.CPS * v2.FS); Pl = SC.breath(f0, v2.CPS, N)
y, ug, ag = v2.synth(areas, lens, vp, addu, f0, Pl, teeth=np.full(nf, art['teeth'][i]), holds=[])
y = np.asarray(y, float); sr = 44100
for t in (0.3, 0.6, 0.9, 1.1):
    s = y[int(t * sr):int((t + 0.08) * sr)]; f, P = welch(s, sr, nperseg=2048); L = 10 * np.log10(P + 1e-20)
    # envelope peaks: smooth over 200 Hz
    E = np.convolve(L, np.ones(9) / 9, 'same'); sel = (f > 1500) & (f < 6000)
    pk, _ = find_peaks(E[sel], prominence=3)
    print(sys.argv[1], 't %.1f  resonance peaks (Hz): %s' % (t, [int(x) for x in f[sel][pk]]))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import stft
f, t, Z = stft(y, sr, nperseg=2048, noverlap=2048 - 64); D = 20 * np.log10(np.abs(Z) + 1e-9); D -= D.max()
plt.figure(figsize=(12, 5)); plt.imshow(D[f < 6000], origin='lower', aspect='auto', extent=[0, len(y) / sr, 0, 6000], vmin=-80, vmax=0, cmap='magma')
plt.title('frozen iy, constant pitch and breath: %s' % sys.argv[1]); plt.tight_layout(); plt.savefig('../research/runs/d6/static_%s.png' % sys.argv[1], dpi=70)
