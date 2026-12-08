"""d114 stages C / D: the per-vowel posture fit to the real singers' whole envelope (0.3-4.5 kHz), with the fast model
(d114_fast: the engine's own tube via score.frame_areas + v2.impulse with the calibrated glottal leak, the engine's own
flow partials at that pitch, radiation, the stage B correction per band).
Cost per vowel (in units of the real singers' spread):
    sum over bands and pitches of ((ours - real) / spread)^2       spread = the band's median q3 - q1 across singers, >= 3 dB
  + ANCH x sum over F1, F2 of (log(F / F_today) / log 1.05)^2       the vowel stays that vowel (a 5 % move costs 1)
  + PRIOR x the posture's Mahalanobis distance^2                    (the d37 prior)
  + the physical limits (g_vowels.phys_penalty) and the tongue-loop limit (d37)
    V2_BODY=male python3 -I d114_fit.py OUT.json [KEYS]   -> {key: x, x_was, F, F_was, bands_was, bands, real, spread}"""
import os, sys, json, pickle, time
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, HERE); sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, score as S, v2, g_vowels as GV, g_tongue as GT
import d114_fast as FA
BODY = os.environ.get('V2_BODY', 'male'); G = 'man' if BODY == 'male' else 'woman'
# key -> (real vowel, [(our MIDI, the real pitch cell), ...]); the calib vowel whose flow partials stand for the source
CELLS = {'male': {'ii': ('IY', [(48, (0, 150)), (55, (150, 220))], 'IY'), 'ah': ('AH', [(55, (150, 220))], 'AA'),
                  'ow0n': ('OW', [(48, (0, 150)), (55, (150, 220))], 'OW'), 'aw0': ('AW', [(55, (150, 220))], 'AA'),
                  'ay0': ('AY', [(55, (150, 220))], 'AA')},
         'female': {'ii': ('IY', [(60, (260, 400)), (64, (260, 400))], 'IY'), 'ow0n': ('OW', [(60, (260, 400)), (64, (260, 400))], 'OW')}}[BODY]
# stage B source check: a band where both vowels share the same real-vs-ours gap (>= 5 dB, vowels within 5 dB of each other)
# is the source, not the tube: left out of the cost (her 3.5-4.5 kHz, +11 dB shared; srccheck.txt). The man has none.
DROP = [int(i) for i in os.environ.get('D114_DROP', '6' if BODY == 'female' else '').split(',') if i]
ANCH = float(os.environ.get('D114_ANCH', '1.0')); PRIOR = float(os.environ.get('D114_PRIOR', '0.05'))
TGP = pickle.load(open('/home/claude/data/d114/targets.pkl', 'rb')); TG = TGP['T']; CAL = pickle.load(open('/home/claude/data/d114/calib.pkl', 'rb'))[BODY]
CR = pickle.load(open('/home/claude/data/d114/calib_%s.pkl' % BODY, 'rb'))
A0 = CAL['share'] * float(np.median([r['a0'] for r in CR])); CORR = np.array(CAL['corr'])
F12 = TGP['F12']
T = S.targets(); R, mu, Ci, P = GV.prior(GV.REF)
sd = np.sqrt(np.diag(np.linalg.inv(Ci))); LO = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; HI = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]


def real(v, cell):
    t = TG[(G, v, cell, 'fit', 'blend')]
    rb, sb = [], []
    for a, b in FA.BANDS:
        m = (F12 >= a) & (F12 < b)
        rb.append(np.nanmedian(t['med'][m])); sb.append(max(3.0, np.nanmedian((t['q3'] - t['q1'])[m])))
    return np.array(rb), np.array(sb), int(t['singers'])


def ug_of(src, midi):
    r = [r for r in CR if r['vowel'] == src and r['midi'] == midi]
    if not r: r = [min(CR, key=lambda r: abs(r['midi'] - midi) + 100 * (r['vowel'] != src))]
    return r[0]['ugk'], r[0]['f0']


MISS = json.load(open(os.environ['D114_MISS'])) if os.environ.get('D114_MISS') else {}     # engine - fast, per 'key midi'
START = json.load(open(os.environ['D114_START'])) if os.environ.get('D114_START') else {}  # an earlier pass's x
KEY = [None]


def bands(x, cells, src):
    n = int(round(S.frame_areas(x, 40)[1] / 0.4)); A, L = S.frame_areas(x, n)
    f, H = FA.transfer(FA.impulse_leak(v2, A, L, A0), v2.FS); out = []
    for midi, _ in cells:
        ug, f0 = ug_of(src, midi); k = np.arange(1, len(ug) + 1); fk = k * f0
        lv = ug + np.interp(fk, f, H) + 20 * np.log10(fk); lv[fk > 0.45 * 44100] = np.nan; lv -= np.nanmax(lv)
        mi = np.array(MISS['%s %d' % (KEY[0], midi)]['miss']) if KEY[0] and ('%s %d' % (KEY[0], midi)) in MISS else 0.0
        out.append(np.array([np.nanmedian(lv[(fk >= a) & (fk < b)]) for a, b in FA.BANDS]) + CORR + mi)
    return np.array(out)


def formants(x):
    n = int(round(S.frame_areas(x, 40)[1] / 0.4)); A, L = S.frame_areas(x, n)
    import sv_fit
    return np.array(sv_fit.formants4(A, L), float)


def fit(key):
    v, cells, src = CELLS[key]; x0 = np.array(T[key], float)
    RB = [real(v, c) for _, c in cells]; F0 = formants(x0); KEY[0] = key
    xs = np.array(START[key]['x'], float) if key in START else x0
    def parts(x):
        b = bands(x, cells, src)
        keep = np.array([j not in DROP for j in range(len(FA.BANDS))])
        e = sum(float(np.nansum((((b[i] - RB[i][0]) / RB[i][1]) ** 2)[keep])) for i in range(len(cells))) / len(cells)
        F = formants(x); an = float(np.sum((np.log(F[:2] / F0[:2]) / np.log(1.05)) ** 2)) if np.all(np.isfinite(F[:2])) else 50.0
        a, seg = GV.GTR.area_function(T['A'], x[:7], T['R'], x[7], x[8], sing=S.SING, **S.body_kw())
        m = float((x[:7] - mu) @ Ci @ (x[:7] - mu)); loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return e, an, m, 10 * loop + GV.phys_penalty(a, seg, x), b, F
    def cost(x):
        x = np.clip(x, LO, HI); e, an, m, ph, _, _ = parts(x); return e + ANCH * an + PRIOR * m + ph
    t0 = time.time(); e0, an0, m0, ph0, b0, _ = parts(x0)
    r = minimize(cost, xs, method='Nelder-Mead', options=dict(maxiter=int(os.environ.get('D114_IT', '700')), xatol=1e-3, fatol=1e-4, adaptive=True))
    x = np.clip(r.x, LO, HI); e, an, m, ph, b, F = parts(x)
    print('%s %s %s: envelope cost %.2f -> %.2f, anchor %.2f, prior %.1f -> %.1f, phys %.2f, F %s -> %s (%.0f s, %d evals)' % (
        BODY, key, v, e0, e, an, m0, m, ph, np.round(F0[:4]), np.round(F[:4]), time.time() - t0, r.nfev), flush=True)
    for i, (midi, c) in enumerate(cells):
        print('   MIDI %d  real %s\n            was  %s\n            now  %s\n         spread  %s' % (midi, ' '.join('%6.1f' % z for z in RB[i][0]),
              ' '.join('%6.1f' % z for z in b0[i]), ' '.join('%6.1f' % z for z in b[i]), ' '.join('%6.1f' % z for z in RB[i][1])), flush=True)
    return dict(x=np.round(x, 4).tolist(), x_was=np.round(x0, 4).tolist(), F=np.round(F[:5]).tolist(), F_was=np.round(F0[:5]).tolist(),
                cost=[round(e0, 3), round(e, 3)], anchor=round(an, 3), prior=[round(m0, 2), round(m, 2)],
                cells=[[midi, list(c)] for midi, c in cells], real=[RB[i][0].round(1).tolist() for i in range(len(cells))],
                spread=[RB[i][1].round(1).tolist() for i in range(len(cells))], bands_was=b0.round(1).tolist(), bands=b.round(1).tolist())


if __name__ == '__main__':
    out_f = sys.argv[1] if os.path.isabs(sys.argv[1]) else os.path.join(HERE, sys.argv[1])
    keys = sys.argv[2].split(',') if len(sys.argv) > 2 else list(CELLS)
    out = json.load(open(out_f)) if os.path.exists(out_f) else {}
    for k in keys:
        if k in out: continue
        out[k] = fit(k); json.dump(out, open(out_f, 'w'), indent=1)
