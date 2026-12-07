"""d110: timbre measures by 1/3 octave (partial frequency), per singer medians, ours vs the real singers' range.
    python3 -I d110_rank.py [TAG]"""
import os, sys, pickle, numpy as np
TAG = sys.argv[1] if len(sys.argv) > 1 else ''
R = pickle.load(open('/home/claude/data/d110/timbre%s.pkl' % TAG, 'rb'))
C = 200 * 2 ** (np.arange(0, 16) / 3); C = C[C < 7000]
def band(f): return int(np.argmin(np.abs(np.log2(C) - np.log2(f))))
def table(meas, sets_real, sex):
    out = []
    for bi, c in enumerate(C):
        per = {}
        for r in R:
            if r['sex'] != sex or band(r['f']) != bi: continue
            if r['set'] in sets_real or r['set'] == 'ours':
                key = 'ours' if r['set'] == 'ours' else r['singer']
                v = meas(r)
                if v is not None: per.setdefault(key, []).append(v)
        real = [np.median(v) for k, v in per.items() if k != 'ours' and len(v) >= 5]
        if len(real) < 4 or 'ours' not in per: continue
        q1, q3 = np.percentile(real, [25, 75]); o = float(np.median(per['ours']))
        out.append((c, o, np.median(real), q1, q3, min(real), max(real), len(real)))
    return out
print('vibrato depth (cents p-p), median per set:', {s: round(float(np.median([r['vib_pp'] for r in R if r['set'] == s and r['k'] == 1])), 0) for s in ('real_straight', 'real_vibrato', 'ours')})
for sex in ('man', 'woman'):
    for name, meas, sets in (('|coupling| dB per 100 cents', lambda r: abs(r['coupling']) if r['vib_pp'] > 30 else None, ('real_vibrato',)),
                             ('flicker dB (vs straight takes: ours has little vibrato)', lambda r: r['flicker'], ('real_straight',)),
                             ('level dB re strongest', lambda r: r['level'], ('real_straight', 'real_vibrato'))):
        print('\n%s, %s: band  ours  real median [middle half]  range  (singers)' % (sex, name))
        for c, o, m, q1, q3, lo, hi, n in table(meas, sets, sex):
            flag = '!!' if (o < lo or o > hi) else ('! ' if (o < q1 or o > q3) else '  ')
            print('  %s %5.0f Hz  %6.2f  %6.2f [%6.2f..%6.2f]  %6.2f..%6.2f (%d)' % (flag, c, o, m, q1, q3, lo, hi, n))
