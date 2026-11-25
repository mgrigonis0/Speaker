"""d45: fit the voice source (geometric fold: pulse skew, vertical phase lag, rest gaps / chink) to the NUS + GTSinger
men's sung vowels read through the formants (d44_tilt.py: H1-H2, A1-A2, A1-A3), vowels aa / eh / iy / ow / uw held
at G3 (147 Hz) and A3 (220 Hz). Error = mean over vowel x pitch x measure of ((ours - singers' median) / max(half the
singers' range, 2 dB))^2. -> research/runs/d45/srcfit.json
    python3 d45_srcfit.py grid        (or: python3 d45_srcfit.py one 'V2_GEO_SKEW=0.3 V2_GEO_PHI=80')"""
import os, sys, json, subprocess, itertools, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd45')
os.makedirs(OUT, exist_ok=True)
T = pd.read_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd44', 'tilt.parquet'))
T = T[T.src.isin(['nus', 'gt'])]; T['pb'] = pd.cut(T.f0, [120, 170, 260], labels=['lo', 'hi'])
G = T.groupby(['singer', 'ph', 'pb'])[['h1h2', 'a1a2', 'a1a3']].median().reset_index()
TGT = {}
for (ph, pb), g in G.groupby(['ph', 'pb']):
    for m in ('h1h2', 'a1a2', 'a1a3'):
        v = g[m].dropna()
        if len(v) >= 4: TGT[(ph, pb, m)] = (float(v.median()), max((v.max() - v.min()) / 2, 2.0))


def run(env):
    res = {}
    procs = []
    for midi, pb in ((50, 'lo'), (57, 'hi')):
        fn = os.path.join(OUT, 'tmp_%s_%d.json' % (abs(hash(json.dumps(env, sort_keys=True))) % 10 ** 8, midi))
        e = dict(os.environ, MIDI=str(midi), TILT_OUT=fn, SUITE_SET='3'); e.update(env)
        procs.append((pb, fn, subprocess.Popen([sys.executable, 'd44_tilt.py', 'env', 'x'], env=e, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
    for pb, fn, p in procs:
        p.wait()
        try: d = pd.read_json(fn); os.remove(fn)
        except Exception: continue
        for _, r in d.iterrows():
            for m in ('h1h2', 'a1a2', 'a1a3'): res[(r.ph, pb, m)] = float(r[m])
    errs = [((res[k] - TGT[k][0]) / TGT[k][1]) ** 2 for k in TGT if k in res and res[k] == res[k]]
    return float(np.mean(errs)) if errs else np.nan, res


if __name__ == '__main__':
    fn = os.path.join(OUT, 'srcfit.json'); hist = json.load(open(fn)) if os.path.exists(fn) else []
    if sys.argv[1] == 'one':
        envs = [dict(kv.split('=') for kv in sys.argv[2].split())] if len(sys.argv) > 2 and sys.argv[2].strip() else [{}]
    else:
        envs = []
        for sk, phi, s in itertools.product([0.0, 0.2, 0.4], [50.0, 70.0, 90.0], [0.0, 0.25, 0.5]):
            envs.append({'V2_GEO_SKEW': str(sk), 'V2_GEO_PHI': str(phi), 'V2_GEO_XR1': str(round(0.03 - 0.025 * s, 4)),
                         'V2_GEO_XR2': str(round(0.06 - 0.045 * s, 4)), 'V2_GEO_CHINK': str(round(0.5 - 0.3 * s, 3))})
    done = {json.dumps(h['env'], sort_keys=True) for h in hist}
    for env in envs:
        if json.dumps(env, sort_keys=True) in done: continue
        err, res = run(env)
        hist.append({'env': env, 'err': err, 'res': {'|'.join(k): v for k, v in res.items()}})
        json.dump(hist, open(fn, 'w'), indent=1)
        print('%.3f' % err, env, flush=True)
    best = sorted([h for h in hist if h['err'] == h['err']], key=lambda h: h['err'])[:5]
    for h in best: print('best %.3f' % h['err'], h['env'])
