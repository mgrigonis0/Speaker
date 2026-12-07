"""d114 figure: the fit-set targets (median, middle half) per vowel with 4+ singers, and the held-out singers' median."""
import os, pickle, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = pickle.load(open('/home/claude/data/d114/targets.pkl', 'rb')); T, F = D['T'], D['F12']; x = np.log2(F)
cells = [(g, v) for g in ('man', 'woman') for v in ('IY', 'AH', 'OW', 'AW', 'AY') if (g, v, (0, 10000), 'fit', 'blend') in T and T[(g, v, (0, 10000), 'fit', 'blend')]['singers'] >= 4]
fig, ax = plt.subplots(2, 4, figsize=(13.33, 6), sharex=True, sharey=True, constrained_layout=True)
for a, (g, v) in zip(ax.flat, cells):
    c = T[(g, v, (0, 10000), 'fit', 'blend')]; h = T.get((g, v, (0, 10000), 'held', 'blend'))
    a.fill_between(x, c['q1'], c['q3'], color='0.75', lw=0); a.plot(x, c['med'], 'k', lw=1.2, label='fit set (%d singers)' % c['singers'])
    if h: a.plot(x, h['med'], color='C1', lw=1, ls='--', label='held out (%d)' % h['singers'])
    a.set_title('%s %s' % (g, v)); a.legend(frameon=False, fontsize=8, loc='lower left')
    a.set_xticks(np.log2([300, 1000, 3000, 10000])); a.set_xticklabels(['300', '1k', '3k', '10k']); a.set_ylim(-65, 5); a.set_xlim(np.log2(150), np.log2(8000))
for a in ax.flat[len(cells):]: a.set_axis_off()
fig.supylabel('partials, dB re the strongest'); fig.supxlabel('Hz')
fig.suptitle('Envelope targets (blend of pop and classical), vowels with 4 or more singers in the fit set', x=0.01, ha='left')
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig_targets.png'), dpi=150); print(len(cells), 'cells')
