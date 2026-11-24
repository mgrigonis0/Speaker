"""d42: quick a-C-a fit of the jet sources' spectra and levels to the NUS men (sung) band levels (d42_fric.py's measure).
Renders a fixed set of sung V-CV pairs (G3, 0.5 s each) under an environment and reports, per class (s sh f h) and for
the vowels, the median band levels re the vowel against the singers' (research/runs/d42/fric_nus_M.json, vhi_nus.json).
    python3 d42_fricfit.py 'V2_GWALL=4 V2_OPOLE=4' ...     one line per setting"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd42')
SET = {'s': ['ah sa[S AA1]', 'ee see', 'oh so', 'ay say'], 'sh': ['ah sha[SH AA1]', 'ee she', 'oh show'],
       'f': ['ah fa[F AA1]', 'ee fee', 'oh foe'], 'h': ['ah ha[HH AA1]', 'ee he', 'oh hoe', 'a home']}
BANDS = ['1-2', '2-4', '4-6', '6-8', '8-11', '11-16']
VB = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 11000), (11000, 16000)]
ONE = r'''
import os, sys, json, numpy as np
sys.path.insert(0, %r); os.environ.setdefault('SUITE_SET', '3')
import line_probe as LP, score as SC, lyrics as LY, d42_fric as D
from scipy.signal import welch
txt = sys.argv[1]; N = [(50, 0.5)] * 2
y, fs, art = LP.render_ours(txt, N); y = np.nan_to_num(np.asarray(y, float))
notes, vt, ev, Tend = SC.timeline(LY.parse(txt, N)); ev = sorted(ev, key=lambda e: e[2])
out = {}
for e in ev:
    if e[1].lower() in D.FR:
        nx = [tv for tv, v in vt if abs(tv - e[3]) < 0.06]
        if not nx: continue
        b = min([x[2] for x in ev if x[2] > nx[0] + 0.02] + [Tend])
        r = D.one(y, fs, e[2], e[3], nx[0], b)
        if r: out['c'] = r
        s = y[int((nx[0] + 0.3 * (b - nx[0])) * fs):int((nx[0] + 0.7 * (b - nx[0])) * fs)]
        f, P = welch(s, fs, nperseg=1024); df = f[1] - f[0]; tot = P.sum() * df
        out['v'] = [float(10 * np.log10(P[(f >= a) & (f < c)].sum() * df / tot + 1e-20)) for a, c in %r]
print('JSON' + json.dumps(out))
''' % (HERE, VB)


def run(envs, par=6):
    env = dict(os.environ, SUITE_SET='3'); env.update(envs)
    jobs = [(c, t) for c in SET for t in SET[c]]; procs = []
    for c, t in jobs:
        procs.append((c, subprocess.Popen([sys.executable, '-c', ONE, t], env=env, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)))
        while sum(p.poll() is None for _, p in procs) >= par: procs[[p.poll() is None for _, p in procs].index(True)][1].wait()
    R = {}; V = []
    for c, p in procs:
        o = p.communicate()[0]; js = [l for l in o.splitlines() if l.startswith('JSON')]
        if not js: continue
        d = json.loads(js[0][4:])
        if 'c' in d: R.setdefault(c, []).append(d['c'])
        if 'v' in d: V.append(d['v'])
    S = {c: {k: float(np.median([r[k] for r in rs])) for k in rs[0]} for c, rs in R.items()}
    S['vowel'] = np.median(V, 0).tolist() if V else None
    return S


def report(name, S):
    nus = json.load(open(os.path.join(OUT, 'fric_nus_M.json'))); vn = json.load(open(os.path.join(OUT, 'vhi_nus.json')))
    err = []
    print('== %s' % name)
    for c in ['s', 'sh', 'f', 'h']:
        if c not in S: continue
        d = [S[c][b] - nus[c][b] for b in BANDS]; err += d
        print('  %-3s level %+5.1f | bands-singers %s | centroid %5.0f (%5.0f)' % (c, S[c]['level'] - nus[c]['level'], ' '.join('%+5.1f' % x for x in d), S[c]['centroid'], nus[c]['centroid']))
    if S.get('vowel'):
        d = [a - b for a, b in zip(S['vowel'], vn)]
        print('  vowel bands-singers (0-1 .. 11-16) %s' % ' '.join('%+5.1f' % x for x in d))
    print('  rms over fricative bands %.2f' % float(np.sqrt(np.mean(np.square(err)))), flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); res = {}
    for spec in sys.argv[1:]:
        envs = dict(kv.split('=') for kv in spec.split()) if spec.strip() else {}
        S = run(envs); res[spec] = S; report(spec or 'defaults', S)
        fn = os.path.join(OUT, 'fricfit.json'); old = json.load(open(fn)) if os.path.exists(fn) else {}
        old.update(res); json.dump(old, open(fn, 'w'), indent=1)
