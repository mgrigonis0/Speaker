"""d85 (copy of d84_vfit, output d85_vowels.json; run with V2_SING_F=0): d84: her own vowel postures for the five vowels VocalSet's women sing (CC BY 4.0; women 1-7, MIDI 59-62, d83's
targets): a e i o u -> aa eh ii oo uu. As d37_ffit (same posture prior, physical limits, start from the man's posture: the
least change that reaches her formants), fitted IN HER ANATOMY to F1 / F2, then corrected for the engine (d48's way):
render the held vowel (opening off), measure it as the women were measured, move the tube target by the miss, refit.
Other vowels keep the man's posture in her anatomy (no safe data for them yet).
    python3 -I d84_vfit.py [passes]  -> d84_vowels.json {key: {x, F_tube, target_women, target_tube, measured}}"""
import json, os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
os.environ['V2_BODY'] = 'female'; sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd83'))
cwd = os.getcwd(); os.chdir(PROTO)
import cfg, d37_ffit as F37
os.chdir(cwd)
import d83_search as D83
MAP = {'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'}
CODE = r"""
import os, sys, json, numpy as np
sys.path.insert(0, %r); sys.path.insert(0, %r)
import d74_model as M, d78_measure as MS
M.set_vowel_map({'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'}); M.set_params({'OPEN_K': 0.0, 'SINGJAW': 0.0})
out = {}
for v in 'aeiou':
    pts = []
    for m in (59, 62):
        y, sr = M.sing(v, m); r = MS.measure(y, sr, 5500.0)
        if r:
            k = max(r, key=lambda q: r[q][-1]); pts.append(r[k][:3])
    out[v] = np.median(pts, 0).tolist() if pts else None
print(json.dumps(out))
""" % (os.path.join(HERE, '..', 'd74'), os.path.join(HERE, '..', 'd78'))


def measured(path):
    e = dict(os.environ, V2_BODY='female', SPEAKER_FEMV84=path)
    r = subprocess.run([sys.executable, '-I', '-c', CODE], env=e, capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    passes = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    tgtw = {v: np.exp(m[:2]) for v, (m, t, n) in D83.women(D83.FIT).items()}
    tube = {v: tgtw[v].copy() for v in tgtw}; res = {}; path = os.path.join(HERE, 'd85_vowels.json')
    for p in range(passes):
        for v, key in MAP.items():
            x = F37.fit(np.array(F37.T_[key], float), tube[v]); F, a, seg = F37.F_of(x)
            res[key] = dict(x=x.tolist(), F_tube=[float(f) for f in F[:3]], target_women=tgtw[v].tolist(), target_tube=tube[v].tolist())
        json.dump(res, open(path, 'w'), indent=1)
        meas = measured(path)
        for v, key in MAP.items():
            if meas.get(v):
                res[key]['measured'] = meas[v]
                miss = np.log(np.array(meas[v][:2]) / tgtw[v]); tube[v] = tube[v] * np.exp(-miss)     # move the tube target by the miss
        json.dump(res, open(path, 'w'), indent=1)
        print('pass', p, {MAP[v]: [round(f) for f in (res[MAP[v]].get('measured') or [0, 0])[:2]] for v in MAP}, 'women', {MAP[v]: np.round(tgtw[v]).tolist() for v in MAP}, flush=True)
