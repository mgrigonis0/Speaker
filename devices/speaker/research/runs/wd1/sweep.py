"""wd2: one setting at a time on the 40 practice lines e1-e40, each condition in a fresh process. Words (nlq.py) and tone (tone.py), paired against the base.
python3 sweep.py NAME SEX BASEFILE LIST.txt [KEYS]    LIST: one condition per line, NAME=VALUE [NAME=VALUE ..]; appends sweep_NAME.jsonl (resumes); sweep.py NAME shows the table"""
import os, sys, json, subprocess, shutil, tempfile, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def job(a):
    sex, base, cond, K = a; import nlq, tone, soundfile as sf, newlines as NL, devlines as DL; A = {**NL.LINES, **DL.LINES, **DL.CHECK}
    d = tempfile.mkdtemp(prefix='swp_'); env = dict(os.environ, OMP_NUM_THREADS='1', **dict(p.split('=', 1) for p in (base + ' ' + cond).split() if '=' in p))
    p = subprocess.run(['python3', os.path.join(HERE, 'multi.py'), sex, d] + K, env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    try: w = [nlq.one(('%s/%s_%s.wav' % (d, sex, k), A[k])) for k in K]; t = [tone.over(*sf.read('%s/%s_%s.wav' % (d, sex, k))[:2], sex) for k in K]; r = dict(c=cond, w=[round(x[0], 4) for x in w], t=round(float(np.mean(t)), 2))
    except Exception as e: r = dict(c=cond, err=repr(e)[:80] + p.stderr[-200:])
    shutil.rmtree(d); return r
def show(f):
    R = [json.loads(l) for l in open(f)]; B = next(r for r in R if r['c'] == '' and 'w' in r); b = np.array(B['w']); print('base %.3f tone %.1f' % (b.mean(), B['t'])); O = []
    for r in R:
        if 'w' not in r: print('failed', r['c'], r.get('err', '')[-120:]); continue
        d = np.array(r['w']) - b
        if r['c']: O.append((d.mean(), d.std() / len(d) ** .5, (d > 0).sum(), (d < 0).sum(), r['t'], r['c']))
    for o in sorted(O, reverse=True): print('%+.3f ~ %.3f  %2d up %2d down  tone %.1f  %s' % o)
if __name__ == '__main__':
    f = os.path.join(HERE, 'sweep_%s.jsonl' % sys.argv[1])
    if len(sys.argv) > 3:
        import nlq; sex, base = sys.argv[2], open(sys.argv[3]).read(); K = sum((nlq.keys(k) for k in (sys.argv[5] if len(sys.argv) > 5 else 'e1-e40').split('+')), [])
        done = {json.loads(l)['c'] for l in open(f)} if os.path.exists(f) else set(); C = [c for c in [''] + [l.strip() for l in open(sys.argv[4]) if l.strip() and l[0] != '#'] if c not in done]
        with mp.get_context('spawn').Pool(4) as p:
            for r in p.imap_unordered(job, [(sex, base, c, K) for c in C]): open(f, 'a').write(json.dumps(r) + '\n')
    show(f)
