"""wd1 / wd2: does a winner hold away from where it was found? Row at other pitches and speeds, and other practice lines, against the same real singers (near.py, layers 14-16).
python3 robust.py SEX BASEFILE BEST.json [BEST2.json ..]      BEST: {"x":.., "env":..} (opt.py's *_best.json); prints distance, base and each candidate, and the change in %"""
import subprocess, json, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sex, basef, files = sys.argv[1], sys.argv[2], sys.argv[3:]; C = [('base', {}, {})] + [(os.path.basename(f)[:-5], (b := json.load(open(f))).get('x', {}), b.get('env', {})) for f in files]
CO = [dict(tr=-3), dict(tr=3), dict(slow=.75), dict(slow=1.3)] + [dict(line=k) for k in os.environ.get('LINES_', 'd2,d5,d9,d13').split(',')]; Q = [(i, j) for j in range(len(CO)) for i in range(len(C))]; NW = 4
env = dict(os.environ, OMP_NUM_THREADS='1', **dict(p.split('=', 1) for p in open(basef).read().split() if '=' in p)); W = [subprocess.Popen([sys.executable, 'worker.py', sex, 'row'], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for _ in range(NW)]; [w.stdout.readline() for w in W]; R = np.full((len(C), len(CO)), np.nan)
def go(w):
    for i, j in Q[w::NW]:
        W[w].stdin.write(json.dumps(dict(CO[j], x=C[i][1], env=C[i][2])) + '\n'); W[w].stdin.flush(); r = json.loads(W[w].stdout.readline()); R[i, j] = np.mean(r['d'][1:]) if 'd' in r else np.nan
with ThreadPoolExecutor(NW) as e: list(e.map(go, range(NW)))
print('%-24s' % '' + ' '.join('%9s' % '='.join(map(str, list(c.items())[0])) for c in CO) + '      mean')
for i, c in enumerate(C): print('%-24s' % c[0][-24:] + ' '.join('%9.3f' % v for v in R[i]) + '  %8.3f' % np.nanmean(R[i]) + ('   %+.1f %% (%d of %d better)' % (100 * (np.nanmean(R[i] / R[0]) - 1), (R[i] < R[0]).sum(), len(CO)) if i else ''))
