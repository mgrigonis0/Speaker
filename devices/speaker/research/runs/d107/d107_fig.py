"""d107 figure: ours (output, and its source alone) against the real men's held-vowel envelopes (d105), per vowel."""
import os, sys, pickle, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
from d105_analyse import F12
body = sys.argv[1] if len(sys.argv) > 1 else 'male'; g = 'man' if body == 'male' else 'woman'
R = pickle.load(open(os.path.join(HERE, 'trace_%s.pkl' % body), 'rb'))
E = pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) + pickle.load(open('/home/claude/data/d106/events.pkl', 'rb'))
fig, ax = plt.subplots(1, len(R), figsize=(13.33, 3.6), sharey=True, constrained_layout=True)
x = np.log2(F12); out = {}
for a, (v, r) in zip(ax, R.items()):
    per = {}
    for e in E:
        if e.get('vowel') == v and e['g'] == g and 'env' in e: per.setdefault(e['singer'], []).append(e['env'].astype(float)[2])
    mids = [np.nanmedian(L, 0) for L in per.values() if len(L) >= 3]
    if mids:
        a.fill_between(x, np.nanpercentile(mids, 25, 0), np.nanpercentile(mids, 75, 0), color='0.7', lw=0)
        a.plot(x, np.nanmedian(mids, 0), color='k', lw=1.2, label='real %s (%d singers)' % (g, len(mids)))
        out[v] = np.nanmedian(mids, 0)
    a.plot(x, r['env'], color='C3', lw=1.2, label='ours')
    a.plot(x, r['env_src'], color='C0', lw=0.8, ls='--', label='ours, source only')
    a.set_title(v); a.set_xticks(np.log2([100, 300, 1000, 3000, 10000])); a.set_xticklabels(['100', '300', '1k', '3k', '10k'])
    a.set_ylim(-60, 5); a.set_xlim(np.log2(80), np.log2(11000))
ax[0].legend(frameon=False, fontsize=8, loc='lower left'); ax[0].set_ylabel('partials, dB re the strongest')
fig.suptitle('Held vowels at %.0f Hz: ours vs real (d105 + d106), envelope read from the partials' % R['IY']['f0'], x=0.01, ha='left')
fig.savefig(os.path.join(HERE, 'fig_%s.png' % body), dpi=150)
for v, r in R.items():
    if v not in out: continue
    d = r['env'] - out[v]; s = r['env_src']
    bands = [(150, 400), (400, 700), (700, 1000), (1000, 1600), (1600, 2200), (2200, 3200), (3200, 4500), (4500, 8000)]
    print(v, 'ours-real', [('%d-%d' % b, round(float(np.nanmedian(d[(F12 >= b[0]) & (F12 < b[1])])), 0)) for b in bands])
    k = np.arange(1, 31); h = r['src']; ok = ~np.isnan(h) & (k <= 20)
    print('   source slope dB/octave (partials 1-20): %.1f; H1-H2 %.1f dB' % (np.polyfit(np.log2(k[ok]), h[ok], 1)[0], h[0] - h[1]))
