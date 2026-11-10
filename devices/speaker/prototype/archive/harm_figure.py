"""Figure for the harmonic-level section: real (median of 3 clips) vs fixed-body ideal vs ours, per band.
Reads ../renders/harm_analysis.json, writes ../renders/harm_real_vs_ours.png"""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = json.load(open('../renders/harm_analysis.json'))
B = ['0-1k', '1-2k', '2-4k', '4-8k']
REAL = ['real soprano', 'real female', 'real male']
def med(names, m):
    return [np.nanmedian([d[n][b][m] if d[n][b][m] is not None else np.nan for n in names]) for b in B]
SER = [('Real singers (median of 3)', REAL, '#2a78d6'),
       ('Same pitch through a fixed body', [n + ' IDEAL copy' for n in REAL], '#eda100'),
       ('Ours: tube v2 baritone', ['tube v2 baritone (dry)'], '#eb6834'),
       ('Ours: tube v2 woman', ['tube v2 woman (dry)'], '#1baf7a')]
PANELS = [('flicker_fast_db', 'Mini instabilities: each harmonic\'s 10-20 Hz level flicker (dB)'),
          ('flicker_vib_db', 'Harmonic pulsing with the vibrato (dB)'),
          ('offphase', 'Body movement: harmonic pulse out of step with pitch (0 = fixed body)')]
INK, MUTED = '#1f1f1e', '#6b6a64'
fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
w = 0.2
for ax, (m, title) in zip(axs, PANELS):
    for i, (lab, names, col) in enumerate(SER):
        ax.bar(np.arange(4) + (i - 1.5) * w, med(names, m), w * 0.9, color=col, label=lab)
    ax.set_xticks(range(4)); ax.set_xticklabels([b.replace('k', ' kHz') for b in B], fontsize=8, color=MUTED)
    ax.set_title(title, fontsize=9.5, color=INK, loc='left')
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c3c2b7')
    ax.tick_params(colors=MUTED, labelsize=8); ax.yaxis.grid(True, color='#ecebe6'); ax.set_axisbelow(True)
axs[0].legend(frameon=False, fontsize=8, loc='upper left')
fig.suptitle('Harmonic by harmonic (dry renders): ours flickers far less below 4 kHz, pulses less with vibrato, '
             'and its body moves less with pitch', fontsize=10.5, color=INK, x=0.01, ha='left')
plt.tight_layout(); plt.savefig('../renders/harm_real_vs_ours.png', dpi=110)
