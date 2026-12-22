import sys, json, numpy as np; sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import d105_analyse as A
fj = '/home/claude/data/d105/vs_female3_straight.json'; d = json.load(open(fj)); X = np.load(fj.replace('.json', '_feat.npz'))
S = X['S0'].astype(float); p = d['phrases'][0]; t0 = p['t0']; ph = p['ph']; idx = lambda t: int(round((t - t0) / A.HOP))
Lm = A.lvl(S, A.MID)
fig, ax = plt.subplots(2, 1, figsize=(16, 7), sharex=True)
ax[0].imshow(np.clip(S, -70, 0).T, aspect='auto', origin='lower', cmap='magma', extent=[0, len(S) * A.HOP, 0, len(A.F12)])
ax[1].plot(np.arange(len(S)) * A.HOP, Lm)
for j, q in enumerate(ph):
    ax[0].text(q[2] - t0, len(A.F12) + 1, q[0], fontsize=7)
    if q[0] in A.VOW:
        s_ = idx(q[2]); a = A.steepest(Lm, s_ - 24, s_ + 24, 1)
        b = A.steepest(Lm, idx(ph[j+1][2]) - 24, idx(ph[j+1][2]) + 10, -1) if j + 1 < len(ph) else None
        for x, c in ((a, 'c'), (b, 'w')):
            if x is not None: ax[0].axvline(x * A.HOP, color=c, lw=0.8); ax[1].axvline(x * A.HOP, color='g' if c == 'c' else 'r', lw=0.8)
fig.savefig('/tmp/chk.png', dpi=110)
