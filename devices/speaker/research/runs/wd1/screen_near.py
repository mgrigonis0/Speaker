"""wd1: settings against near.py (distance of our Row from real singers of the same sex). Four renders at a time, scored as they come.
python3 screen_near.py NAME SEX BASEFILE CANDFILE      appends to near_<NAME>.jsonl, skips what is there; score = distance / the real singers' own mean distance, layers 14-16 (1 = as near as a real singer is; lower = nearer)"""
import os, sys, json, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
name, sex, basef, candf = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE); os.environ['NEAR_THREADS'] = '1'
import near as NR
BASE = [l for l in open(basef).read().split() if '=' in l]; CAND = ['BASE'] + [c.split('#')[0].strip() for c in open(candf) if c.split('#')[0].strip()]; LOG = 'near_%s.jsonl' % name; SCR = '/home/claude/data/scr/'; os.makedirs(SCR, exist_ok=True)
done = {(r := json.loads(l))['c']: r for l in open(LOG)} if os.path.exists(LOG) else {}
def render(c):
    e = dict(p.split('=', 1) for p in BASE + (c.split() if c != 'BASE' else [])); f = SCR + 'row_' + hashlib.md5((sex + ' '.join(sorted(k + '=' + v for k, v in e.items()))).encode()).hexdigest()[:12] + '.wav'
    if not os.path.exists(f):
        p = subprocess.run(['python3', 'render.py', sex, 'row', f], env=dict(os.environ, OMP_NUM_THREADS='1', **e), capture_output=True)
        if p.returncode: return c, None, p.stderr.decode()[-150:]
    return c, f, ''
J = lambda r: float(np.mean(r['z'][1:]))
with ThreadPoolExecutor(4) as ex:
    for t in as_completed([ex.submit(render, c) for c in dict.fromkeys(CAND) if c not in done]):
        c, f, er = t.result()
        if not f: print('FAILED', c, er, flush=True); continue
        try: zt, z, x = NR.near(sex, [f], show=False)[0]
        except Exception as x_: print('FAILED', c, x_, flush=True); continue
        r = dict(c=c, f=f, z=[round(float(v), 4) for v in x], p={k: round(float(v[1:].mean()), 1) for k, v in z.items()}); done[c] = r; open(LOG, 'a').write(json.dumps(r) + '\n'); print('%-46s %6.4f   %s' % (c, J(r), r['z']), flush=True)
print('--- nearest first'); b = J(done['BASE'])
for r in sorted((r for r in done.values() if r['c'] in CAND), key=J)[:25]: print('%-46s %+6.2f %%  %s' % (r['c'], 100 * (J(r) / b - 1), r['z']))
