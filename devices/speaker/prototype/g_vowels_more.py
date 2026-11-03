"""Slice 1: the English vowels VocalSet does not sing (ih, ey, ae, ah, aw, uh) as articulator targets on the geometric
model, with the same fit as G-a.1 (g_vowels.fit: reference person, singer's technique, posture prior). Targets: the
mapped singer targets of sv_fit.json (MRI formants x the singers / MRI ratios of the nearest cardinal vowels; F3 / F4
at low weight because the mapping is weaker there). Cardinal vowels come from g_vowels.json (G-a.1, VocalSet).
Output: renders/g_vowels_more.json. Run: python3 g_vowels_more.py [names,...]  (resumable)"""
import os, sys, json
import numpy as np
import g_tract as GTR, g_vowels as GV

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')
MORE = ['ih', 'ey', 'ae', 'ah', 'aw', 'uh']
W_MAPPED = np.array([1.0, 1.0, 0.3, 0.15])      # as sv_fit for mapped vowels: F1, F2 trusted, F3 / F4 weak


def main(only=None):
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    T = json.load(open(os.path.join(HERE, '..', 'renders', 'sv_fit.json')))['vowels']
    A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    near = {'ih': ['i', 'e'], 'ey': ['e', 'i'], 'ae': ['a', 'e'], 'ah': ['a', 'o'], 'aw': ['o', 'a'], 'uh': ['u', 'o']}
    for v in (only or MORE):
        if v in res and not only: continue
        t = np.array(T[v]['target'], float)
        starts = [np.array(G[c]['x']) for c in near[v]] + [np.r_[mu, 0.6, 0.3]]
        x, c = GV.fit(A, t, R, mu, Ci, starts, W_MAPPED)
        F, a, seg = GV.formants(A, x, R)
        err = 100 * (F / t - 1)
        ok = bool(abs(err[0]) <= 5 and abs(err[1]) <= 5)
        res[v] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=t.tolist(), err_pct=np.round(err, 1).tolist(),
                      pass_F1F2_5pct=ok, length=round(float(seg.sum()), 2), source=T[v].get('source'))
        print('%s F %s target %s err %% %s %s' % (v, np.round(F), t, np.round(err, 1), 'PASS' if ok else 'FAIL'), flush=True)
        json.dump(res, open(OUT, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1].split(',') if len(sys.argv) > 1 else None)
