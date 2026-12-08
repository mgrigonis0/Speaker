"""d114 stage C (2): shared anatomy numbers, each alone, on the man's fitted postures (fast model): band change re today.
    V2_BODY=male python3 -I d114_shared2.py "V2_EPI_A=0.2" "V2_EPI_L=3.0" ..."""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = r'''
import sys, json, numpy as np; sys.path.insert(0, %r)
import d114_fit as FT
fits = json.load(open(%r))
print('JSON' + json.dumps({k: FT.bands(np.array(r['x']), [tuple(c) for c in r['cells']], FT.CELLS[k][2]).mean(0).tolist() for k, r in fits.items()}))
''' % (HERE, os.path.join(HERE, 'fit_%s.json' % os.environ.get('V2_BODY', 'male')))
def run(extra):
    env = dict(os.environ); env.update(extra)
    p = subprocess.run([sys.executable, '-I', '-c', CODE], env=env, capture_output=True, text=True)
    for ln in p.stdout.splitlines():
        if ln.startswith('JSON'): return {k: np.array(v) for k, v in json.loads(ln[4:]).items()}
    raise RuntimeError(p.stderr[-1500:])
base = run({})
for a in sys.argv[1:]:
    ex = dict(kv.split('=') for kv in a.split()); t = run(ex); d = np.array([t[k] - base[k] for k in base])
    print('%-28s mean over vowels %s   (2.2-2.8 per vowel %s)' % (a, ' '.join('%+5.1f' % z for z in d.mean(0)), ' '.join('%+.1f' % z for z in d[:, 4])), flush=True)
