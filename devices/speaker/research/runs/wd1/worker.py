"""wd1: a standing worker for searches: renders with postures / settings changed in place (no restart) and measures the distance to the real singers.
stdin: one JSON a line {"x": {vowel key: 9 posture numbers}, "env": {NAME: V}, "out": file or null, "line": another line's key, "tr": semitones, "slow": x length}   stdout: {"d": [layers 6, 14, 15, 16; 1 = a real singer], "pen": .., "s": ..}
python3 worker.py SEX TEXTKEY(row | row4)      base settings from the environment"""
import os, sys, json, time
sex, key = sys.argv[1:3]; os.environ['V2_BODY'] = sex; os.environ.setdefault('NEAR_THREADS', '1'); real_out = os.dup(1); os.dup2(2, 1); OUT = os.fdopen(real_out, 'w')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL, devlines as DL; L_ = {**NL.LINES, **DL.LINES, **DL.CHECK}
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
import ast
MODS = [m for m in list(sys.modules.values()) if getattr(m, '__file__', None) and os.path.isfile(m.__file__) and os.path.dirname(os.path.abspath(m.__file__)) == os.path.abspath(PROTO)]; TOP = {}
for m_ in MODS:                                                        # settings read once at start-up: the lines that read them, to be run again
    src = open(m_.__file__).read()
    for st in ast.parse(src).body:
        g_ = ast.get_source_segment(src, st) or ''
        if isinstance(st, ast.Assign) and 'environ.get(' in g_:
            for nm in set(__import__('re').findall(r"environ\.get\('([A-Z0-9_]+)'", g_)): TOP.setdefault(nm, []).append((m_, g_, [t.id for t in st.targets if isinstance(t, ast.Name)]))
LAST = set(); FROM = {}
for m_ in MODS:
    for a in vars(m_): FROM.setdefault(a, []).append(m_)
def reread(names):
    for nm in names:
        for m_, g_, tg in TOP.get(nm, []):
            old = {t: vars(m_).get(t) for t in tg}; exec(g_, vars(m_))
            for t in tg:                                               # copies made by 'from x import NAME'
                for o in FROM.get(t, []):
                    if o is not m_ and vars(o).get(t) is old[t] and old[t] is not None and not isinstance(old[t], (bool, int, str)): setattr(o, t, vars(m_)[t])
f = '/tmp/wk_%d.wav' % os.getpid()
LINES = [k for k in os.environ.get('WK_LINES', '').split(',') if k]      # wd2: with lines set, every point is measured on Row + these, by nearness and by words
if LINES:
    import near_more as NM, tone as TO, nll, torch, scipy.signal as ss
    REF = np.concatenate([REF, NM.more(sex)], 1); PR, WM = nll.model(); CTX = 500; enc = WM.model.encoder        # Whisper on 10 s instead of 30 (three times quicker; WK check in note)
    enc.embed_positions = torch.nn.Embedding.from_pretrained(enc.embed_positions.weight[:CTX].clone()); WM.config.max_source_positions = CTX; enc.config.max_source_positions = CTX; enc.max_source_positions = CTX; torch.set_num_threads(1)
def words(y, sr, tx):
    x = ss.resample_poly(y, 160, sr // 100).astype(np.float32); x = x / (np.abs(x).max() + 1e-9) * .8; F = PR(x, sampling_rate=16000, return_tensors='pt').input_features[:, :, :2 * CTX]; t = PR.tokenizer.encode(' ' + tx[0].upper() + tx[1:] + '.', add_special_tokens=False); pre = PR.tokenizer.convert_tokens_to_ids(['<|startoftranscript|>', '<|notimestamps|>'])
    with torch.inference_mode(): L = torch.log_softmax(WM(input_features=F, decoder_input_ids=torch.tensor([pre + t])).logits[0], -1)
    return float(np.mean([max(-10, float(L[1 + k, w])) for k, w in enumerate(t[:-1])]))
def render(q):
    tx, nn = (L_[q['line']], NL.notes(L_[q['line']], sex)) if q.get('line') else (TEXT, N); nn = [(m_ + q.get('tr', 0), d_ * q.get('slow', 1)) for m_, d_ in nn]; y, sr, _, _ = voice.sing(tx, nn); y = np.asarray(y, float); return tx, .8 * y / np.abs(y).max(), sr
def loud(y, sr, n):
    h = int(.02 * sr); e = np.array([(y[i * h:i * h + h] ** 2).mean() for i in range(len(y) // h)] + [0] * 3)[:n]; return e > np.percentile(e, 90) * 1e-3
for line in sys.stdin:
    q = json.loads(line); t = time.time()
    try:
        for k, v in T0.items(): T[k] = v.copy()
        for m_ in MODS:                                                # what was worked out for the last postures
            for c_ in [a for a in vars(m_) if a.endswith('_CACHE')]: getattr(m_, c_).clear()
        for k, v in q.get('x', {}).items(): T[k] = np.array(v, float)
        for k in list(os.environ):
            if k not in ENV0: del os.environ[k]
        os.environ.update(ENV0); os.environ.update(q.get('env') or {}); NOW = set(q.get('env') or {}); reread(LAST | NOW); LAST = NOW; S._BODYKW.clear(); df = list(GV.GTR.area_function.__defaults__); df[2] = GV.GTR.EPI; GV.GTR.area_function.__defaults__ = tuple(df)      # the larynx tube is a default argument
        P = [np.array(pen(np.array(v, float))) for v in q.get('x', {}).values()]; D_, WD, TN = [], [], []
        for c in ([dict(line=q['line'])] if q.get('line') else ([] if q.get('norow') else [{}]) + [dict(line=k) for k in q.get('lines', LINES)]):
            np.random.seed(1); t1 = time.time(); tx, y, sr = render({**q, **c}); t2 = time.time(); g = (q['out'][:-4] + '_' + (c.get('line') or key) + '.wav') if q.get('out') else f; sf.write(g, y, sr); A = NR.feat(g); t3 = time.time()
            if LINES: L = loud(y, sr, A.shape[1]); L = np.r_[L, [False] * (A.shape[1] - len(L))].astype(bool); WD.append(round(words(y, sr, tx), 4)); TN.append(round(TO.over(y, sr, sex), 2))
            else:
                NR.ROW1 = tx; j = g[:-4] + '.ph.json'
                if os.path.exists(j): os.remove(j)
                L = NR.lab(NR.align(g), A.shape[1]) != ''
            t4 = time.time(); D_.append([round(float(v), 5) for v in NR.knn(A[:, L], REF).mean(1) / M]); TM = [round(v, 1) for v in (t2 - t1, t3 - t2, t4 - t3, time.time() - t4)]
        r = dict(d=D_ if LINES else D_[0], w=WD, tone=TN, pen=[p.round(3).tolist() for p in P], s=round(time.time() - t, 1), tm=TM)
    except Exception as e: import traceback; traceback.print_exc(); r = dict(err=repr(e)[:200])
    print(json.dumps(r), file=OUT, flush=True)
