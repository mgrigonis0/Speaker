import sys, os, glob; sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import human_bench as HB, atlas as AT, d24_vot as DV
from scipy.io import wavfile
def spec(x, sr):
    x = x * np.hanning(len(x)); S = np.abs(np.fft.rfft(x, 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / sr)
    return f, 10 * np.log10(S + 1e-20)
M = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]
    if name.split('_')[0] not in AT.MEN: continue
    seg = HB.labels(name); x = None
    for i in range(len(seg) - 1):
        a, b, p = seg[i]
        if p != 'k' or seg[i + 1][2] not in ('ow', 'ao', 'uw', 'aa'): continue
        if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
        c0, d0 = seg[i + 1][:2]; vt, br, rl = DV.vot(x, sr, a, b, d0, True)
        if not np.isfinite(rl): continue
        fr, s = spec(x[int((rl - 0.004) * sr):int((rl + 0.020) * sr)], sr); _, v = spec(x[int((c0 + 0.4 * (d0 - c0)) * sr):int((c0 + 0.4 * (d0 - c0) + 0.024) * sr)], sr)
        M.append(s - np.max(v))
m = np.median(M, 0)
plt.figure(figsize=(9, 4)); k = np.convolve(m, np.ones(9) / 9, 'same'); plt.plot(fr, k, 'k', lw=2, label='men k (n %d) re vowel peak' % len(M))
import lines as LN, score as SC, lyrics as LY, v2
art = SC.build(LY.parse(*LN.LINES['moon']), v2.CPS); b = [t for t, p in art['releases'] if p == 'k'][0]
for tag in sys.argv[1:]:
    sr, y = wavfile.read('../renders/d24/moon_%s.wav' % tag); y = y.astype(float)
    fr2, s = spec(y[int((b - 0.004) * sr):int((b + 0.020) * sr)], sr); _, v = spec(y[int((b + 0.12) * sr):int((b + 0.144) * sr)], sr)
    plt.plot(fr2, np.convolve(s - np.max(v), np.ones(9) / 9, 'same'), label=tag)
plt.xlim(0, 10000); plt.ylim(-70, 0); plt.legend(); plt.grid(alpha=.3); plt.xlabel('Hz'); plt.title('k burst, 24 ms from the release')
plt.savefig('../research/runs/d24/cold_k_spec.png', dpi=80)
