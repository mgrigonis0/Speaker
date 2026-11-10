"""Figure for research/notes/performance-dynamics.md: loudness and brightness inside notes, real vs ours.
Reads out/perf_series.npz (written by perf_analysis.py). Writes ../renders/perf_level_vs_brightness.png"""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import perf_analysis as P
d = np.load('out/perf_series.npz')
ROWS = [('real soprano', 'Real soprano (E4, classical)'), ('real female', 'Real female (pop)'),
        ('tube v2 woman (dry)', 'Ours: tube v2 woman (dry)'), ('tube v2 baritone (dry)', 'Ours: tube v2 baritone (dry)')]
BLUE, ORANGE, INK, MUTED = '#2a78d6', '#eb6834', '#1f1f1e', '#6b6a64'
fig, axs = plt.subplots(len(ROWS), 1, figsize=(11, 9), sharey=True)
for ax, (key, title) in zip(axs, ROWS):
    lev, tilt = d[key + '|level'], d[key + '|tilt']
    R = P.notes(d[key + '|f0'], d[key + '|voiced'])
    for k, (a, b) in enumerate(R):
        t = np.arange(a, b) / P.FR
        ax.plot(t, P.bp(lev[a:b], None, 3), color=BLUE, lw=2, label='Loudness' if k == 0 else None)
        ax.plot(t, P.bp(tilt[a:b], None, 3), color=ORANGE, lw=2, label='Brightness' if k == 0 else None)
    ax.axhline(0, color='#d9d8d2', lw=1, zorder=0)
    ax.set_title(title, loc='left', fontsize=10, color=INK)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c3c2b7')
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_ylabel('dB vs note mean', fontsize=8, color=MUTED)
axs[0].legend(loc='upper right', frameon=False, fontsize=9, ncol=2)
axs[-1].set_xlabel('time (s); steady notes only, slow movement (<3 Hz)', fontsize=8, color=MUTED)
fig.suptitle('Inside held notes: real level swells by 1-3 dB; ours is dead flat, then fades',
             fontsize=11, color=INK, x=0.01, ha='left')
plt.tight_layout(); plt.savefig('../renders/perf_level_vs_brightness.png', dpi=110)
