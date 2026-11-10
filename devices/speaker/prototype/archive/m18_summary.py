"""M18 summary: per-man validation on known contrasts, then the K0.2-K0.4 measures from the men who pass.

Validation (fixed before the full run, 2026-11-05; a man's part is used only if its check passes):
  V-lips   'a' context: median lip aperture at p b closures < at t d k g closures by >= 3 mm
  V-front  'a' context: front aperture at t d < at p b k g by >= 3 mm
  V-back   'a' context: back (velar) aperture at k g < at p b t d by >= 3 mm
  V-port   port aperture at m n closures > at p b t d by >= 2 mm (velum lowered for nasals)
  V-velum  velum oral surface lower at m n closure than in the vowel before, by >= 1.5 mm (0.6 px)
  V-jaw    bVt: chin lower in bat / pot / bought than in beat / boot by >= 2 mm, and chin-edge vs patch tracker agree
           (Pearson r >= 0.8 over the man's bVt words)
  V-phar   bVt: pharynx (middle level) narrower in pot / bought than in beat / bit / boot by >= 3 mm
Measures (medians [p25, p75], n tokens; mm):
  jaw share of the closing = chin rise (vowel -> late closure) / aperture closed at the place (vowel -> late closure);
  velum during the hold = oral-surface height late - early closure (p b t d after a / o, where oral air lies below it);
  port during the hold; pharynx width late - early and late - vowel; larynx patch dy late - early; voiced minus
  voiceless paired per man and vowel.
Usage (prototype/): python3 m18_summary.py IN.json [IN2.json ...] -> ../renders/m18_summary.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'renders', 'm18_summary.json')


def sub(a, b):
    return None if a is None or b is None else a - b


def q(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return [round(float(np.percentile(v, p)), 2) for p in (25, 50, 75)] + [len(v)] if v else [None, None, None, 0]


def med(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.median(v)) if v else np.nan


def cons(w):
    return w[2] if len(w) == 5 else w[2:4] if len(w) == 6 else w[2:-2]


def load(paths):
    T, skipped = [], []
    for p in paths:
        d = json.load(open(p)); T += d['tokens']; skipped += d['skipped']
    return T, skipped


def validate(T):
    subs = sorted({t['sub'] for t in T}); V = {}
    for s in subs:
        S = [t for t in T if t['sub'] == s]; C = [t for t in S if t['list'] != '04_bvt']; B = [t for t in S if t['list'] == '04_bvt']
        A = lambda key, cs, v='a', i=3: med([t[key][i] for t in C if cons(t['w']) in cs and t['w'][0] == v])
        r = {}
        r['lips'] = A('lips', ['t', 'd', 'k', 'g']) - A('lips', ['p', 'b'])
        r['front'] = A('front', ['p', 'b', 'k', 'g']) - A('front', ['t', 'd'])
        r['back'] = A('back', ['p', 'b', 't', 'd']) - A('back', ['k', 'g'])
        r['port'] = med([t['port'][2] for t in C if cons(t['w']) in ('m', 'n')]) - \
            med([t['port'][2] for t in C if cons(t['w']) in ('p', 'b', 't', 'd')])
        r['velum'] = med([t['velum_low'][0] - t['velum_low'][2] for t in C if cons(t['w']) in ('m', 'n')
                          and None not in (t['velum_low'][0], t['velum_low'][2])])
        J = lambda ws: med([t['jaw'][2] for t in B if t['w'] in ws])
        r['jaw'] = J(['beat', 'boot']) - J(['bat', 'pot', 'bought'])
        a = [(t['jaw'][2], -t['patch_jaw'][0][2]) for t in B if t['jaw'][2] is not None and t['patch_jaw'][0][2] is not None]
        r['jaw_r'] = float(np.corrcoef(np.array(a).T)[0, 1]) if len(a) > 4 else np.nan
        P = lambda ws: med([t['phar'][1][2] for t in B if t['w'] in ws])
        r['phar'] = P(['beat', 'bit', 'boot']) - P(['pot', 'bought'])
        ok = dict(lips=r['lips'] >= 3, front=r['front'] >= 3, back=r['back'] >= 3, port=r['port'] >= 2,
                  velum=r['velum'] >= 1.5, jaw=r['jaw'] >= 2 and r['jaw_r'] >= 0.8, phar=r['phar'] >= 3)
        V[s] = dict(values={k: (round(v, 2) if np.isfinite(v) else None) for k, v in r.items()},
                    ok={k: bool(v) for k, v in ok.items()}, n_tokens=len(S))
    return V


def measures(T, V):
    out = {}; good = lambda t, k: V[t['sub']]['ok'][k]
    C = [t for t in T if t['list'] != '04_bvt']
    # jaw share of closing per place and vowel
    for place, cs, key in (('labial', 'pb', 'lips'), ('alveolar', 'td', 'front'), ('velar', 'kg', 'back')):
        for v in 'aoe':
            X = [t for t in C if cons(t['w']) in list(cs) and t['w'][0] == v and good(t, 'jaw') and good(t, key)
                 and None not in (t[key][0], t[key][2], t['jaw'][0], t['jaw'][2])]
            sh = [(t['jaw'][2] - t['jaw'][0]) / (t[key][0] - t[key][2]) for t in X if t[key][0] - t[key][2] > 3]
            out['jaw_share|%s|%s' % (place, v)] = q(sh)
            out['jaw_rise_mm|%s|%s' % (place, v)] = q([t['jaw'][2] - t['jaw'][0] for t in X])
            out['aperture_closed_mm|%s|%s' % (place, v)] = q([t[key][0] - t[key][2] for t in X])
            out['aperture_at_closure_mm|%s|%s' % (place, v)] = q([t[key][3] for t in X])
    # velum during stop holds (p b t d after a / o)
    for grp, cs in (('voiceless', 'pt'), ('voiced', 'bd')):
        X = [t for t in C if cons(t['w']) in list(cs) and t['w'][0] in 'ao' and good(t, 'velum')
             and None not in (t['velum_low'][1], t['velum_low'][2])]
        out['velum_hold_up_mm|%s' % grp] = q([t['velum_low'][2] - t['velum_low'][1] for t in X])
        out['velum_hold_absmove_mm|%s' % grp] = q([abs(t['velum_low'][2] - t['velum_low'][1]) for t in X])
        out['velum_vs_vowel_up_mm|%s' % grp] = q([t['velum_low'][2] - t['velum_low'][0] for t in X])
        Y = [t for t in C if cons(t['w']) in list(cs) and good(t, 'port')]
        out['port_late_mm|%s' % grp] = q([t['port'][2] for t in Y])
    X = [t for t in C if cons(t['w']) in ('m', 'n') and good(t, 'velum') and None not in (t['velum_low'][0], t['velum_low'][2])]
    out['velum_lowering_nasal_mm'] = q([t['velum_low'][0] - t['velum_low'][2] for t in X])
    out['port_nasal_mm'] = q([t['port'][2] for t in C if cons(t['w']) in ('m', 'n') and good(t, 'port')])
    # cavity: pharynx and larynx during stop holds
    for grp, cs in (('voiceless', 'ptk'), ('voiced', 'bdg')):
        X = [t for t in C if cons(t['w']) in list(cs) and good(t, 'phar')]
        for i in range(3):
            out['phar%d_hold_mm|%s' % (i, grp)] = q([t['phar'][i][2] - t['phar'][i][1] for t in X if None not in t['phar'][i]])
            out['phar%d_vs_vowel_mm|%s' % (i, grp)] = q([t['phar'][i][2] - t['phar'][i][0] for t in X if None not in t['phar'][i]])
        X = [t for t in C if cons(t['w']) in list(cs)]
        out['larynx_hold_down_mm|%s' % grp] = q([sub(t['patch_larynx'][0][2], t['patch_larynx'][0][1]) for t in X])
        out['larynx_vs_vowel_down_mm|%s' % grp] = q([sub(t['patch_larynx'][0][2], t['patch_larynx'][0][0]) for t in X])
        out['closure_ms|%s' % grp] = q([1000 * (t['t_close'][1] - t['t_close'][0]) for t in X])
    # voiced minus voiceless, paired per man x vowel x place x rep
    pairs = {'b': 'p', 'd': 't', 'g': 'k'}; D = {}
    idx = {(t['sub'], t['rep'], t['w']): t for t in C}
    for (s, rep, w), t in idx.items():
        c = cons(w)
        if c in pairs:
            u = idx.get((s, rep, w.replace(c, pairs[c])))
            if u is None:
                continue
            if V[s]['ok']['phar']:
                for i in range(3):
                    if None not in (t['phar'][i][2], u['phar'][i][2], t['phar'][i][0], u['phar'][i][0]):
                        D.setdefault('phar%d_widen_voiced_minus_voiceless' % i, []).append(
                            (t['phar'][i][2] - t['phar'][i][0]) - (u['phar'][i][2] - u['phar'][i][0]))
            a, b = sub(t['patch_larynx'][0][2], t['patch_larynx'][0][0]), sub(u['patch_larynx'][0][2], u['patch_larynx'][0][0])
            if a is not None and b is not None:
                D.setdefault('larynx_down_voiced_minus_voiceless', []).append(a - b)
    for k, v in D.items():
        out['paired|' + k] = q(v)
    # jaw per vowel (bVt), centred per man and rep
    B = [t for t in T if t['list'] == '04_bvt' and V[t['sub']]['ok']['jaw']]; Jv = {}
    for s in {t['sub'] for t in B}:
        for rep in ('r1', 'r2'):
            X = [t for t in B if t['sub'] == s and t['rep'] == rep and t['jaw'][2] is not None]
            if len(X) < 10:
                continue
            m = np.mean([t['jaw'][2] for t in X])
            for t in X:
                Jv.setdefault(t['w'], []).append(t['jaw'][2] - m)
    for w, v in Jv.items():
        out['jaw_per_vowel_mm|%s' % w] = q(v)
    return out


if __name__ == '__main__':
    T, skipped = load(sys.argv[1:]); V = validate(T)
    n = {k: sum(v['ok'][k] for v in V.values()) for k in next(iter(V.values()))['ok']}
    M = measures(T, V)
    json.dump(dict(n_men=len(V), n_tokens=len(T), skipped=skipped, validation_pass=n, validation=V, measures=M),
              open(OUT, 'w'), indent=0)
    print('men', len(V), 'tokens', len(T), 'skipped files', len(skipped)); print('validation passes:', n)
    for s, v in V.items():
        bad = [k for k, ok in v['ok'].items() if not ok]
        if bad:
            print('  %s fails %s %s' % (s, bad, {k: v['values'][k] for k in bad}))
    for k, v in M.items():
        print('%-48s %s' % (k, v))
