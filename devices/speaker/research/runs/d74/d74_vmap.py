"""d74: which of our vowel targets each VocalSet vowel is: our candidates sung on MIDI 48, the same measurement, the
nearest in log F1 / F2 to the fit men's median on 46-51 (measured, not picked by ear) -> d74_vmap.json"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d74_model as M, d74_search as S
CAND = {'a': ['aa', 'ah', 'ae'], 'e': ['ey', 'eh', 'ih', 'ey0n'], 'i': ['ii', 'ih'], 'o': ['aw', 'oo', 'ow0', 'ow1', 'uh'], 'u': ['uu', 'uh', 'ow1']}
D = json.load(open(os.path.join(HERE, 'd74_vocalset.json'))); men = {}
for v in 'aeiou':
    L = []
    for s in S.FIT:
        pts = [F[:2] for t in S.TECH for mi, F in D.get(s, {}).get(t, {}).get(v, {}).items() if 46 <= int(mi) <= 51]
        if pts: L.append(np.median(pts, 0))
    men[v] = np.median(L, 0)
out = {}; rep = {}
for v, cs in CAND.items():
    best = None
    for c in cs:
        M.set_vowel_map({v: c}); r = M.point(v, 48)
        d = float(np.sqrt(((np.log(r[:2]) - np.log(men[v])) ** 2).sum())) if r else 9.0
        rep['%s:%s' % (v, c)] = [r[:2] if r else None, round(d, 3)]
        if best is None or d < best[0]: best = (d, c)
    out[v] = best[1]
print(json.dumps(rep), out, {v: np.round(men[v]).tolist() for v in men})
json.dump({'map': out, 'men': {v: men[v].tolist() for v in men}, 'candidates': rep}, open(os.path.join(HERE, 'd74_vmap_detail.json'), 'w'), indent=1)
json.dump(out, open(os.path.join(HERE, 'd74_vmap.json'), 'w'))
