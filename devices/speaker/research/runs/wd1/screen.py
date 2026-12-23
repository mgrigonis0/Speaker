"""wd1: automatic screen. For one voice, each candidate setting on top of a base: rendered on some practice lines (4 at a time), scored by nll.py
(words) and margin.py (consonants), paired with the base line by line. Appends to screen_<NAME>.jsonl, skips what is there.
python3 screen.py NAME SEX LINES(comma) BASEFILE CANDFILE      CANDFILE: one candidate a line: "NAME=V NAME=V" """
import os, sys, json, subprocess, shutil, hashlib, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
name, sex, lines, basef, candf = sys.argv[1:6]; lines = lines.split(','); HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
sys.argv = ['x', '/nonexistent/*']
import margin as MG, nll as NL_
import torch; torch.set_num_threads(4)
BASE = open(basef).read().split(); CAND = [c.strip() for c in open(candf) if c.strip() and c[0] != '#']; LOG = 'screen_%s.jsonl' % name
SCR = '/home/claude/data/scr/'; os.makedirs(SCR, exist_ok=True)
def render(c):
    env = dict(os.environ, OMP_NUM_THREADS='1'); env.update(p.split('=', 1) for p in BASE + c.split() if '=' in p); d = SCR + hashlib.md5((sex + ' '.join(sorted(k + '=' + env[k] for k in {p.split('=')[0] for p in BASE + c.split() if '=' in p}))).encode()).hexdigest()[:12]
    ch = [lines[i::4] for i in range(4)]; P = [subprocess.Popen(['python3', 'multi.py', sex, d] + x, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for x in ch if x]; er = [p.communicate()[1][-200:] for p in P]
    return d, [e for e, p in zip(er, P) if p.returncode]
def score(d):
    T = [(d + '/%s_%s.wav' % (sex, k), NL_.ALL[k]) for k in lines]; w = NL_.score(T); m = [[x for _, x in MG.tokens(f, t)] for f, t in T]; return dict(w=[round(x, 3) for x in w], m=[[round(x, 2) for x in q] for q in m])
done = {json.loads(l)['c']: json.loads(l) for l in open(LOG)} if os.path.exists(LOG) else {}
def cmp(a, b):
    dw = np.array(a['w']) - np.array(b['w']); dm = np.concatenate([np.array(x) - np.array(y) for x, y in zip(a['m'], b['m'])]); return dw.mean(), dw.std() / len(dw) ** .5, dm.mean(), dm.std() / len(dm) ** .5
def one(c):
    if c in done: return
    t = time.time(); d, er = NEXT.pop(c).result() if c in NEXT else render(c)
    if er: print('FAILED', c, er[0], flush=True); done[c] = None; open(LOG, 'a').write(''); return
    r = dict(c=c, d=d, **score(d)); done[c] = r; open(LOG, 'a').write(json.dumps(r) + '\n')
    if c == 'BASE': print('BASE words %.3f consonants %.2f' % (np.mean(r['w']), np.mean(np.concatenate(r['m']))), flush=True)
    else: x = cmp(r, done['BASE']); print('%-44s words %+.3f ~%.3f  cons %+.2f ~%.2f  J %+.3f  (%.0f s)' % ((c,) + x + (x[0] + .15 * x[2], time.time() - t)), flush=True)
NEXT = {}
with ThreadPoolExecutor(1) as ex:                                   # one candidate rendered ahead while the last is scored
    Q = ['BASE'] + [c for c in CAND if c not in done]
    for i, c in enumerate(Q):
        if i + 1 < len(Q) and Q[i + 1] not in done: NEXT[Q[i + 1]] = None
        if c not in NEXT or NEXT[c] is None: NEXT[c] = ex.submit(render, c)
        if i + 1 < len(Q): NEXT[Q[i + 1]] = ex.submit(render, Q[i + 1])
        one(c)
R = [r for r in done.values() if r and r['c'] != 'BASE' and r['c'] in CAND]; print('--- best'); 
for r in sorted(R, key=lambda r: -(cmp(r, done['BASE'])[0] + .15 * cmp(r, done['BASE'])[2]))[:15]: x = cmp(r, done['BASE']); print('%-44s words %+.3f ~%.3f  cons %+.2f ~%.2f' % ((r['c'],) + x))
