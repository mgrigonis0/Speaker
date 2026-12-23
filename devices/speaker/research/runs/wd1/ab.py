"""wd2: do the search's gains look like fitting single lines? For the running mean: words and nearness, line by line, on the whole practice pool, against the base.
python3 ab.py SEX BASEFILE BEST.json"""
import subprocess, json, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sex, basef, f = sys.argv[1:4]; b = json.load(open(f)); P = ['d%d' % i for i in range(1, 17)]
env = dict(os.environ, OMP_NUM_THREADS='1', WK_LINES='d4', **dict(p.split('=', 1) for p in open(basef).read().split() if '=' in p)); W = [subprocess.Popen([sys.executable, 'worker.py', sex, 'row4'], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for _ in range(4)]; [w.stdout.readline() for w in W]; R = {}
def go(w):
    for k in P[w::4]:
        for t, x in (('a', {}), ('b', dict(x=b['x'], env=b['env']))): W[w].stdin.write(json.dumps(dict(x, norow=1, lines=[k])) + '\n'); W[w].stdin.flush(); r = json.loads(W[w].stdout.readline()); R[t, k] = (np.mean(r['d'][0][1:]), r['w'][0], r['tone'][0])
with ThreadPoolExecutor(4) as e: list(e.map(go, range(4)))
A = np.array([[*R['a', k], *R['b', k]] for k in P]); print(' '.join('%s %+.2f/%+.0f%%' % (k, r[4] - r[1], 100 * (r[3] / r[0] - 1)) for k, r in zip(P, A))); print('words %.2f -> %.2f, nearness %+.1f %%, tone %.1f -> %.1f' % (A[:, 1].mean(), A[:, 4].mean(), 100 * (A[:, 3] / A[:, 0] - 1).mean(), A[:, 2].mean(), A[:, 5].mean()))
