"""D19: diphthong targets from the NUS men's sung paths (d19_diph.py, diph_men.json): the start at 25 % and the end at
90 % of the vowel (10 % carries the consonant's transition). ow (n 419): 521 / 1109 -> 430 / 1038; aw (n 109): 701 / 1350
-> 536 / 1152. F3 / F4 at low weight toward the nearest cardinal's fit (o for ow, a / u for aw). Fitted as the archive's
g_vowels_more (posture prior). Keys ow0m ow1m aw0 aw1 in renders/g_vowels_more.json (SPEAKER_DIPH=1 uses them).
    python3 d19_fit.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')
if __name__ == '__main__':
    D = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd19', 'diph_men.json')))
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    ow = D['NUS men ow (all)']; aw = D['NUS men aw (all)']
    T = dict(ow0m=([ow['F1'][1], ow['F2'][1]], 'o', ['o', 'a']), ow1m=([ow['F1'][4], ow['F2'][4]], 'o', ['o', 'u']),
             aw0=([aw['F1'][1], aw['F2'][1]], 'a', ['a', 'e']), aw1=([aw['F1'][4], aw['F2'][4]], 'u', ['o', 'u']))
    res = json.load(open(OUT)); A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    for k, (f12, card, near) in T.items():
        t = np.array(f12 + G[card]['F'][2:4], float); w = np.array([1.0, 1.0, 0.3, 0.15])
        starts = [np.array(G[c]['x']) for c in near] + [np.r_[mu, 0.6, 0.3]]
        x, c = GV.fit(A, t, R, mu, Ci, starts, w); F, a, seg = GV.formants(A, x, R); err = 100 * (F / t - 1)
        res[k] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=t.tolist(), err_pct=np.round(err, 1).tolist(),
                      length=round(float(seg.sum()), 2), source='NUS men sung path (d19)')
        print(k, 'F', np.round(F), 'target', t, 'err %', np.round(err, 1), flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
