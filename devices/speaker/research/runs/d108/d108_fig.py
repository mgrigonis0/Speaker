"""d108 figure: the top joins, real (VocalSet straight, same song) vs ours, over time at 1/12 octave, per voice.
Each panel: median over singers (each singer's median first) of the band levels re the held vowel."""
import os, sys, pickle, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
from d105_analyse import F12, CLS
R_ = [e for e in pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) if e['take'].startswith('vs_') and e['take'].endswith('_straight')]
O_ = pickle.load(open('/home/claude/data/d108%s/events.pkl' % os.environ.get('D108_TAG', ''), 'rb'))
SEX = lambda e: 'man' if ('male' in e['singer'] and 'female' not in e['singer']) else 'woman'
def med(evs, key):
    per = {}
    for e in evs: per.setdefault(e['singer'], []).append(e[key].astype(float))
    m = [np.median(v, 0) for v in per.values()]
    return np.median(m, 0) if m else None
CASES = [('entry', 'stop+', 'after b / d / g', [-150, 200]), ('exit', 'stop+', 'into b / d / g', [-200, 150]), ('entry', 'liquid', 'after l / r', [-150, 200])]
fig, ax = plt.subplots(4, 3, figsize=(13.33, 9), sharey=True, constrained_layout=True)
yt = [np.argmin(np.abs(F12 - f)) for f in (100, 300, 1000, 3000, 10000)]
for j, (key, cls, lab, ext) in enumerate(CASES):
    for i, (sx, who) in enumerate([(s, w) for s in ('man', 'woman') for w in ('real', 'ours')]):
        E = R_ if who == 'real' else O_
        sel = [e for e in E if SEX(e) == sx and key in e and 'vowel' in e and CLS.get(e['prev' if key == 'entry' else 'next'], '-') == cls and e['dur'] > 0.2]
        M = med(sel, key); a = ax[i, j]
        if M is None: a.set_axis_off(); continue
        im = a.imshow(np.clip(M, -40, 10).T, aspect='auto', origin='lower', extent=ext + [0, len(F12)], cmap='magma', vmin=-40, vmax=10, interpolation='nearest')
        a.axvline(0, color='c', lw=0.6); a.set_title('%s, %s: vowel %s (%d singers)' % (who, sx, lab, len({e['singer'] for e in sel})), fontsize=9)
        a.set_yticks(np.array(yt) + 0.5); a.set_yticklabels(['100', '300', '1k', '3k', '10k'])
for a in ax[-1]: a.set_xlabel('ms re the vowel %s' % 'entry / exit')
fig.colorbar(im, ax=ax, label='dB re the held vowel, band by band', shrink=0.5)
fig.suptitle('Row bench: the same song, real singers (VocalSet) vs ours, the joins that rank worst', x=0.01, ha='left')
fig.savefig(os.path.join(HERE, 'fig_joins.png'), dpi=150); print('ok')
