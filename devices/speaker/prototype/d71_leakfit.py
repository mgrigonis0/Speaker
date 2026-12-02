"""d71: the s's leak path's two numbers (area, length) scored on a held s against the sung men's s shape (mean of the
GT tenor and NUS men: -6 dB width 4600 Hz; re 4-8 kHz: 2-4k -18.0, 8-10k -2.9, 10-12k -10.4, 12-16k -14.8), within an
anatomical range (interdental gaps and the buccal corridors: 0.05-1 cm^2, 0.7-2.5 cm; leaving behind the incisors).
    python3 d71_leakfit.py   -> research/runs/d71/leakfit.json"""
import os, sys, json, subprocess, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd71'); os.makedirs(OUT, exist_ok=True)
REF = dict(width=4600, bands=[-18.0, -2.9, -10.4, -14.8])
GRID = [(a, l) for a in (0.1, 0.3, 0.6, 1.0) for l in (0.7, 1.5, 2.5)]


def one(g):
    a, l = g
    env = dict(os.environ, V2_LEAK='1', V2_LEAK_A=str(a), V2_LEAK_L=str(l), TAG='a%.1f_l%.1f' % g)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'd70_shold.py')], env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    w = float(r.split('width')[1].split('|')[0]); b = [float(t.split()[1]) for t in r.split('|')[1].split('k ')[1:5]] if False else None
    vals = [float(v) for v in r.split('|')[1].split()[1::2]]
    return g, r, w, vals


if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: res = p.map(one, GRID)
    out = []
    for (a, l), r, w, vals in res:
        d = abs(np.log(w / REF['width'])) * 10 + float(np.mean(np.abs(np.array(vals[:4]) - REF['bands'])))
        out.append(dict(A=a, L=l, width=w, bands=vals, score=d)); print('%-60s score %.1f' % (r, d), flush=True)
    json.dump(out, open(os.path.join(OUT, 'leakfit.json'), 'w'), indent=1)
