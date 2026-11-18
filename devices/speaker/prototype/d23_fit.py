"""D23: vowel targets refitted to real sung English (men: NUS-48E sung, 12 men, + GTSinger's tenor; vowels_real.json and
the diphthong paths measured here at 25 / 90 %). Our targets came from VocalSet singers' cardinal vowels (classical, isolated
a e i o u) and MRI-mapped extras: every one sits 100-400 Hz back of the men's sung English (d23_vowels: ah 1023 vs 1368, ao
877 vs 1128, ay's start 1082 vs 1443, uh 1012 vs 1428 ...). Fitted as g_vowels does (posture prior, physical limits);
F1-F3 from the men, F4 from the nearest cardinal at low weight. -> renders/g_vowels_eng.json (SPEAKER_VSET=eng).
    python3 d23_fit.py"""
import os, sys, json, collections
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, g_tract as GTR, g_vowels as GV
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_eng.json')
def paths(vs, per=150):
    I = json.load(open(refs.INDEX)); bag = collections.defaultdict(list)
    for w, L in I.items():
        for t in L:
            if t['sex'] != 'M' or t['mode'] != 'sung' or t['src'] not in ('nus', 'gts'): continue
            for a, b, p in t['phones']:
                if p in vs and b - a >= 0.10 and len(bag[p]) < per: bag[p].append((t, a, b))
    out = {}
    for v, L in bag.items():
        R = []
        for t, a, b in L:
            tt = dict(t); tt['a'], tt['b'] = a, b
            try:
                x, sr, t0 = refs.load(tt, pad=0.03)
                F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
                R.append([[F.get_value_at_time(k, a + q * (b - a) - t0) for k in (1, 2, 3)] for q in (0.25, 0.9)])
            except Exception: pass
        m = np.nanmedian(np.array(R), 0); out[v] = (m[0].tolist(), m[1].tolist(), len(R))
    return out
if __name__ == '__main__':
    real = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd23', 'vowels_real.json')))['sung']
    P = paths(['ay', 'ey', 'oy', 'ow', 'aw'])
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    F4 = {c: G[c]['F'][3] for c in 'aeiou'}
    T = {'aa': (real['aa']['F'], 'a'), 'ae': (real['ae']['F'], 'a'), 'ah': (real['ah']['F'], 'a'), 'aw': (real['ao']['F'], 'o'),
         'eh': (real['eh']['F'], 'e'), 'ih': (real['ih']['F'], 'i'), 'ii': (real['iy']['F'], 'i'), 'uh': (real['uh']['F'], 'u'),
         'uu': (real['uw']['F'], 'u'), 'ax': (real['ah']['F'], 'a'),
         'ey': (P['ey'][0], 'e'), 'ey1': (P['ey'][1], 'i'), 'ay0': (P['ay'][0], 'a'), 'ay1': (P['ay'][1], 'i'),
         'oy0': (P['oy'][0], 'o'), 'oy1': (P['oy'][1], 'i'), 'ow0': (P['ow'][0], 'o'), 'ow1': (P['ow'][1], 'o'),
         'aw0': (P['aw'][0], 'a'), 'aw1': (P['aw'][1], 'u')}
    A = GTR.anatomy(GV.REF); R, mu, Ci, Pp = GV.prior(GV.REF); res = {}
    if os.path.exists(OUT): res = json.load(open(OUT))
    for k, (f, card) in T.items():
        if k in res: continue
        t = np.array(list(f[:3]) + [F4[card]], float); w = np.array([1.0, 1.0, 0.5, 0.15])
        starts = [np.array(G[c]['x']) for c in (card, 'a', 'e')] + [np.r_[mu, 0.6, 0.3]]
        x, c = GV.fit(A, t, R, mu, Ci, starts, w); F, a, seg = GV.formants(A, x, R)
        res[k] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=np.round(t).tolist(), err_pct=np.round(100 * (F / t - 1), 1).tolist(),
                      source='men sung English (NUS + GTSinger tenor), d23')
        json.dump(res, open(OUT, 'w'), indent=1)
        print('%-4s target %s -> F %s' % (k, np.round(t[:3]).astype(int), np.round(F[:3]).astype(int)), flush=True)
    print('paths', {k: (np.round(v[0][:2]).astype(int).tolist(), np.round(v[1][:2]).astype(int).tolist(), v[2]) for k, v in P.items()})
