"""d107: each trace (our man's held vowels under one setting) against the real men's range, band by band.
Per band: ours - the real men's median (dB); in brackets how many vowels sit inside the real men's middle half."""
import os, sys, glob, pickle, numpy as np
sys.path.insert(0, '../d105'); from d105_analyse import F12
g = sys.argv[1] if len(sys.argv) > 1 else 'man'; body = 'male' if g == 'man' else 'female'
E = pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) + pickle.load(open('/home/claude/data/d106/events.pkl', 'rb'))
B = [(150, 400), (400, 700), (700, 1000), (1000, 1600), (1600, 2200), (2200, 3200), (3200, 4500), (4500, 8000)]
bm = lambda x, a, b: np.nanmedian(x[(F12 >= a) & (F12 < b)])
REF = {}
for v in ('IY', 'EH', 'AA', 'OW', 'UW'):
    per = {}
    for e in E:
        if e.get('vowel') == v and e['g'] == g and 'env' in e: per.setdefault(e['singer'], []).append(e['env'].astype(float)[2])
    m = np.array([[bm(np.nanmedian(L, 0), a, b) for a, b in B] for L in per.values() if len(L) >= 3])
    REF[v] = (np.nanmedian(m, 0), np.nanpercentile(m, 25, 0), np.nanpercentile(m, 75, 0))
print('%-22s' % 'setting', ' '.join('%9s' % ('%g-%gk' % (a / 1000, b / 1000)) for a, b in B), ' |mean err|  src slope')
for f in sorted(glob.glob('trace_%s*.pkl' % body)):
    R = pickle.load(open(f, 'rb')); D = []; IN = []
    for v, r in R.items():
        o = np.array([bm(r['env'], a, b) for a, b in B]); med, lo, hi = REF[v]; D.append(o - med); IN.append((o >= lo) & (o <= hi))
    D = np.array(D); IN = np.array(IN)
    k = np.arange(1, 31); sl = np.median([np.polyfit(np.log2(k[:20][~np.isnan(r['src'][:20])]), r['src'][:20][~np.isnan(r['src'][:20])], 1)[0] for r in R.values()])
    print('%-22s' % f[6:-4], ' '.join('%5.0f (%d)' % (d, n) for d, n in zip(np.nanmedian(D, 0), IN.sum(0))), '  %6.1f    %6.1f' % (np.nanmean(np.abs(D)), sl))
