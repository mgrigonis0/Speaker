import sys, os, glob; sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import human_bench as HB, atlas as AT, v2, line_probe as LP, lines as LN
v2.TRACE = 1
y, fs, art = LP.render_ours(*LN.LINES['moon']); x = np.asarray(y, float); sr = int(fs); tr = np.asarray(v2.LAST_TRACE)
b = [t for t, p in art['releases'] if p == 'k'][0]
fig, ax = plt.subplots(4, 2, figsize=(13, 10))
def show(col, x, sr, b, title, tr=None):
    s = x[int((b - 0.05) * sr):int((b + 0.12) * sr)]; t = np.arange(len(s)) / sr * 1000 - 50
    ax[0, col].plot(t, s); ax[0, col].set_title(title)
    ax[1, col].specgram(s, NFFT=128, Fs=sr, noverlap=112, cmap='magma', vmin=-160 if s.std() < 1 else None); ax[1, col].set_ylim(0, 10000)
    if tr is not None:
        n = slice(int((b - 0.05) * v2.FS), int((b + 0.12) * v2.FS)); tt = np.arange(n.stop - n.start) / v2.FS * 1000 - 50
        ax[2, col].plot(tt, tr[n, 4] / 980.0); ax[2, col].set_ylabel('drop at narrowest, cmH2O')
        ax[3, col].plot(tt, tr[n, 0]); ax[3, col].set_ylabel('amin cm2'); ax[3, col].set_ylim(0, 0.6)
show(0, x, sr, b, 'ours: the cold', tr)
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]
    if name.split('_')[0] not in AT.MEN: continue
    seg = HB.labels(name); hit = [s for i, s in enumerate(seg[:-1]) if s[2] == 'k' and seg[i + 1][2] == 'ow']
    if hit:
        sr2, xm = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav')); show(1, xm, sr2, hit[0][1], 'man %s k-ow' % name); break
plt.tight_layout(); plt.savefig('../research/runs/d24/cold_k_zoom.png', dpi=80)
