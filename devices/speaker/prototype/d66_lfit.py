"""d66: the lateral's two numbers within the literature's ranges (channels' combined area 0.3-2 cm^2: Narayanan et al. 1997
0.1-0.5 a side, Zhang & Espy-Wilson 2004 ~1 a side sustained; pocket 2-4 cm: Zhang 3.1, Narayanan's channels 4-5.7 cm
from the lips with the contact at 1-2 cm), scored on the real l's spectral shape: the onset l's 1/3-octave bands 1-5 kHz
re 0.1-1 kHz against the GTSinger tenor's sung onset l's (d66_lref, n 286), on "a la lee" (two onset l's).
    python3 d66_lfit.py   -> research/runs/d66/lfit.json"""
import os, sys, json, subprocess, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REF = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd66', 'lref.json')))['gt sung on']
GRID = [(a, lp) for a in (0.45, 0.6, 0.8) for lp in (4.0, 4.6, 5.2)] if os.environ.get("D66_FINE") else [(a, lp) for a in (0.3, 0.6, 1.0, 2.0) for lp in (2.0, 3.1, 4.0)]


def one(g):
    a, lp = g
    env = dict(os.environ, V2_LATERAL='1', V2_LAT_A=str(a), V2_LAT_LP=str(lp), SUITE_SET='3')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'd66_ltest.py')], env=env, capture_output=True, text=True).stdout
    rows = [l for l in r.splitlines() if l.startswith('l ')]
    B = []; F = []
    for l in rows:
        B.append([float(t.split(':')[1]) for t in l.split('bands ')[1].split()])
        F.append([float(v) for v in l.split('F ')[1].split()[0].split('/')[:3]])
    return g, np.mean(B, 0).tolist(), np.mean(F, 0).tolist(), 'finite True' in r


if __name__ == '__main__':
    ref = np.array(REF['bands'][:7])
    with mp.get_context('fork').Pool(2) as p: res = p.map(one, GRID)
    out = []
    for (a, lp), B, F, ok in res:
        d = float(np.mean(np.abs(np.array(B[:7]) - ref)))
        out.append(dict(A=a, LP=lp, bands=B, F=F, finite=ok, dist=d))
        print('A %.1f LP %.1f  dist %.1f dB  F %s  bands %s  %s' % (a, lp, d, '/'.join('%.0f' % v for v in F), ' '.join('%+.0f' % v for v in B), '' if ok else 'NOT FINITE'), flush=True)
    print('ref bands', ' '.join('%+.0f' % v for v in REF['bands']), 'F', REF['F'])
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd66', 'lfit_fine.json' if os.environ.get('D66_FINE') else 'lfit.json'), 'w'), indent=1)
