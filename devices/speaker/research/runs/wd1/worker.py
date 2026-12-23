"""wd1: a standing worker for searches: renders with postures / settings changed in place (no restart) and measures the distance to the real singers.
stdin: one JSON a line {"x": {vowel key: 9 posture numbers}, "env": {NAME: V}, "out": file or null}   stdout: {"d": [layers 6, 14, 15, 16; 1 = a real singer], "pen": .., "s": ..}
python3 worker.py SEX TEXTKEY(row | row4)      base settings from the environment"""
import os, sys, json, time
sex, key = sys.argv[1:3]; os.environ['V2_BODY'] = sex; os.environ.setdefault('NEAR_THREADS', '1'); real_out = os.dup(1); os.dup2(2, 1); OUT = os.fdopen(real_out, 'w')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL
PROTO = NL.PROTO; os.chdir(PROTO); sys.path.insert(0, PROTO)
import numpy as np, cfg, voice, v2, score as S, g_vowels as GV, g_tongue as GT, soundfile as sf
sys.path.insert(0, HERE); import near as NR
MEL = [(0, 3), (0, 3), (0, 2), (2, 1), (4, 3), (4, 2), (2, 1), (4, 2), (5, 1), (7, 6)]; TX = 'row row row your boat gently down the stream'; n = {'row': 9, 'row4': 5}[key]; T = S.targets(); T0 = {k: np.array(v, float) for k, v in T.items() if k not in ('A', 'R')}
N = [(NL.TONIC[sex] + p, .25 * d) for p, d in MEL][:10 if n == 9 else 5]; TEXT = ' '.join(TX.split()[:n]); NR.ROW1 = TEXT; ENV0 = dict(os.environ)
R = NR.real(sex); B = NR.base(sex, R); REF = np.concatenate([R[s][0] for s in R], 1); M = np.array([B[s][0][:, B[s][1] != ''].mean(1) for s in B]).mean(0)
RR, mu, Ci, _ = GV.prior(GV.REF)
def pen(x):
    a, seg = GV.GTR.area_function(T['A'], x[:7], T['R'], x[7], x[8], sing=S.SING, **S.body_kw()); return float(GV.phys_penalty(a, seg, x) + 10 * max(0., GT.span(x[:7], RR) - 1.2 * np.pi)), float((x[:7] - mu) @ Ci @ (x[:7] - mu))
print(json.dumps(dict(ready=1, T={k: v.tolist() for k, v in T0.items() if v.shape == (9,)}, sd=np.sqrt(np.diag(np.linalg.inv(Ci))).tolist())), file=OUT, flush=True)
f = '/tmp/wk_%d.wav' % os.getpid(); D0 = None
for line in sys.stdin:
    q = json.loads(line); t = time.time()
    try:
        for k, v in T0.items(): T[k] = v.copy()
        for k, v in q.get('x', {}).items(): T[k] = np.array(v, float)
        for k in list(os.environ):
            if k not in ENV0: del os.environ[k]
        os.environ.update(ENV0); os.environ.update(q.get('env') or {}); np.random.seed(1)
        P = [np.array(pen(np.array(v, float))) for v in q.get('x', {}).values()]
        y, sr, _, _ = voice.sing(TEXT, N); y = np.asarray(y, float); g = q.get('out') or f; sf.write(g, .8 * y / np.abs(y).max(), sr); j = g[:-4] + '.ph.json'
        if os.path.exists(j): os.remove(j)
        A = NR.feat(g); L = NR.lab(NR.align(g), A.shape[1]); d = NR.knn(A, REF)[:, L != ''].mean(1) / M
        r = dict(d=[round(float(v), 5) for v in d], pen=[p.round(3).tolist() for p in P], s=round(time.time() - t, 1))
    except Exception as e: r = dict(err=repr(e)[:200])
    print(json.dumps(r), file=OUT, flush=True)
