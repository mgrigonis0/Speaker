"""Summary of m17_rtmri_body.json (K0.2-K0.4): medians [p25, p75] over tokens; subjects counted. Usage: python3 m17_summary.py"""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'renders', 'm17_rtmri_body.json')))['tokens']
q = lambda v: [round(float(np.percentile(v, p)), 2) for p in (25, 50, 75)] + [len(v)]
VL, VD = 'ptk', 'bdg'
out = {}
# jaw: raise from V1 to late closure (mm, + = up)
for c in 'ptkbdg':
    for v in 'aoe':
        T = [t for t in D if t['c'] == c and t['v'] == v]
        if T:
            out['jaw_raise|%s|%s' % (c, v)] = q([-(t['jaw'][2][0] - t['jaw'][0][0]) for t in T])
# jaw share of the alveolar closing (t, d after a / o / e)
for v in 'aoe':
    T = [t for t in D if t['c'] in 'td' and t['v'] == v and t['alv'][0] - t['alv'][2] > 3]
    if T:
        out['jaw_share_alv|%s' % v] = q([-(t['jaw'][2][0] - t['jaw'][0][0]) / (t['alv'][0] - t['alv'][2]) for t in T])
# larynx (mm, + = down) early and late closure; pharynx width change late - V1 (mm), 3 levels
for grp, cs in (('voiceless', VL), ('voiced', VD)):
    T = [t for t in D if t['c'] in cs]
    out['larynx_down_early|%s' % grp] = q([t['larynx'][1][0] - t['larynx'][0][0] for t in T])
    out['larynx_down_late|%s' % grp] = q([t['larynx'][2][0] - t['larynx'][0][0] for t in T])
    out['larynx_down_late_minus_early|%s' % grp] = q([t['larynx'][2][0] - t['larynx'][1][0] for t in T])
    for k in range(3):
        out['phar%d_widen_late|%s' % (k, grp)] = q([t['phar'][k][2] - t['phar'][k][0] for t in T])
        out['phar%d_widen_hold|%s' % (k, grp)] = q([t['phar'][k][2] - t['phar'][k][1] for t in T])
    # velum: movement during the hold (late - early), labial + alveolar only (velars: tongue enters the region)
    T2 = [t for t in T if t['c'] in 'pbtd']
    out['velum_up_hold|%s' % grp] = q([-(t['velum'][2][0] - t['velum'][1][0]) for t in T2])
    out['velum_move_hold|%s' % grp] = q([float(np.hypot(t['velum'][2][0] - t['velum'][1][0], t['velum'][2][1] - t['velum'][1][1])) for t in T2])
    out['root_advance_late|%s' % grp] = q([-(t['root'][2][1] - t['root'][0][1]) for t in T])
    out['root_advance_hold|%s' % grp] = q([-(t['root'][2][1] - t['root'][1][1]) for t in T])
    out['closure_ms|%s' % grp] = q([1000 * (t['t_close'][1] - t['t_close'][0]) for t in T])
# validity: alveolar gap at late closure, t / d vs p / b (order check of the segmentation)
for cs in ('td', 'pb'):
    out['alv_gap_late|%s' % cs] = q([t['alv'][2] for t in D if t['c'] in cs])
out['n_subjects'] = len({t['sub'] for t in D}); out['n_tokens'] = len(D)
json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm17_summary.json'), 'w'), indent=0)
for k, v in out.items():
    print('%-40s %s' % (k, v))
