"""lr7: her spectrum vs the real women (lr2's measure, `one()` from lr2/ltas.py): long-term spectrum of the sung vowels
on 1/6-octave bands re 100 Hz-5 kHz, and the resonance contrast (0.3-3 kHz). Also the women's spread per band.
    python3 -I ltas_her.py TAG [TAG ...]   (ours from /home/claude/data/d108_TAG/ours_female*.json)"""
import sys, json, glob, numpy as np
src = open('../lr2/ltas.py').read().split('out = {}')[0]; exec(src)
R = []; RC = []
for jf in sorted(glob.glob('/home/claude/data/d105/vs_female*_straight.json')):
    d = json.load(open(jf))
    if not d['phrases']: continue
    lt, c = one(d['take']['f'], [q for p in d['phrases'] for q in p['ph']]); R.append(lt); RC.append(c)
R = np.array(R); med = np.median(R, 0); lo, hi = np.percentile(R, [25, 75], 0)
sel = [i for i, f in enumerate(BANDS) if i % 2 == 0]
print('%-10s' % 'band Hz', ' '.join('%6d' % BANDS[i] for i in sel))
print('%-10s' % 'real', ' '.join('%+6.1f' % med[i] for i in sel), ' contrast %.2f [%.2f %.2f]' % (np.median(RC), *np.percentile(RC, [25, 75])))
print('%-10s' % 'real IQR', ' '.join('%6.1f' % (hi[i] - lo[i]) for i in sel))
for tag in sys.argv[1:]:
    O = []; OC = []
    for jf in sorted(glob.glob('/home/claude/data/d108_%s/ours_female*.json' % tag)):
        d = json.load(open(jf)); lt, c = one(d['take']['f'], [q for p in d['phrases'] for q in p['ph']]); O.append(lt); OC.append(c)
    dd = np.median(np.array(O), 0) - med
    print('%-10s' % (tag + '-real'), ' '.join('%+6.1f' % dd[i] for i in sel), ' contrast %.2f' % np.median(OC))
