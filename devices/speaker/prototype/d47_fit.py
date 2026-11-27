"""d47: fit SPEAKER_F0SHAPE2's placement / speed through the engine: render the 22 lines, measure (d47_trans.py), move
each class's t50 by (singers - ours) and its 10-90 time by (singers / ours)^0.8; ITER passes. Singers = NUS men +
GTSinger tenor pooled medians. -> research/runs/d47/fit.json
    python3 d47_fit.py ITER"""
import os, sys, json, subprocess, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd47')
def table(srcs):
    d = pd.concat([pd.read_parquet(os.path.join(OUT, 'trans_%s.parquet' % s)) for s in srcs]); P = d[d.kind == 'pair'].copy()
    P['j'] = np.digitize(P.I.abs(), [150, 250, 400]); P['upi'] = P.up.astype(int)
    return P.groupby(['upi', 'j']).agg(n=('I', 'size'), t50=('t50', 'median'), dur=('dur', 'median'), over=('over', 'median'))
S = table(['nus', 'gt'])
adj = {}; hist = []
n_it = int(sys.argv[1]) if len(sys.argv) > 1 else 2
for it in range(n_it + 1):
    tag = 'D47F%d' % it
    env = dict(os.environ, SUITE_SET='3', SPEAKER_F0SHAPE2='1', SPEAKER_F0FRESH='1', SPEAKER_F0SHAPE2_ADJ=json.dumps(adj))
    subprocess.run([sys.executable, 'd46_rend.py', tag], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([sys.executable, 'd47_trans.py', 'ours:' + tag], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    O = table(['ours_' + tag])
    J = S.join(O, rsuffix='_o', how='inner')
    print('pass', it, adj); print(J[['n', 'n_o', 't50', 't50_o', 'dur', 'dur_o', 'over', 'over_o']].round(3).to_string(), flush=True)
    hist.append({'adj': dict(adj), 'table': J.reset_index().to_dict('records')}); json.dump(hist, open(os.path.join(OUT, 'fit.json'), 'w'), indent=1)
    if it == n_it: break
    for (u, j), r in J.iterrows():
        if r.n_o < 5: continue
        k = '%d_%d' % (u, j)
        if r.t50 == r.t50 and r.t50_o == r.t50_o: adj['t50_' + k] = float(np.clip(adj.get('t50_' + k, 0.0) + (r.t50 - r.t50_o), -0.12, 0.12))
        if r.dur == r.dur and r.dur_o == r.dur_o and r.dur_o > 0: adj['dur_' + k] = float(np.clip(adj.get('dur_' + k, 1.0) * (r.dur / r.dur_o) ** 0.8, 0.4, 2.5))
