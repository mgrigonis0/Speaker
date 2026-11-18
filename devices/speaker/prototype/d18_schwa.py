"""D18 (2026-11-18): the unstressed vowel (schwa, CMU AH0) as its own articulator target. Measured target: the NUS men's
sung vowel after dh (n 134; mostly "the"): F1-F4 median 536 / 1430 / 2570 / 3618 Hz (GTSinger's tenor, 100 sung
"the": F1 409, F2 1468). Fit as the archive's g_vowels_more (same fitter, posture prior, F3 / F4 at low weight), into
renders/g_vowels_more.json as 'ax'. Before: every AH (stressed or not) used 'ah' (F1 576, F2 1023: a back [ɔ]-like
vowel from mapped MRI formants), heard as "wa" in "the".
    python3 d18_schwa.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')
T = np.array([536.0, 1430.0, 2570.0, 3618.0]); W = np.array([1.0, 1.0, 0.3, 0.15])
if __name__ == '__main__':
    res = json.load(open(OUT)); A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    starts = [np.array(G[c]['x']) for c in ('e', 'a', 'o')] + [np.array(res['ah']['x']), np.r_[mu, 0.6, 0.3]]
    x, c = GV.fit(A, T, R, mu, Ci, starts, W)
    F, a, seg = GV.formants(A, x, R); err = 100 * (F / T - 1)
    res['ax'] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=T.tolist(), err_pct=np.round(err, 1).tolist(),
                     pass_F1F2_5pct=bool(abs(err[0]) <= 5 and abs(err[1]) <= 5), length=round(float(seg.sum()), 2),
                     source='NUS men, sung vowel after dh (n 134), d18')
    json.dump(res, open(OUT, 'w'), indent=1)
    print('ax F', np.round(F), 'target', T, 'err %', np.round(err, 1))
