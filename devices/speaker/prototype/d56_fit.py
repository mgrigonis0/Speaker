"""d56: fit the cluster timing (SPEAKER_XART2_K, SPEAKER_FFHAND) on the singers' s>f and s>w joins (d56_join): render the
suite lines holding them (ONLY), score rms of the join curves (2-6k, 6-11k) + |first's level| / 2.
    python3 d56_fit.py   -> research/runs/d56/fit.json"""
import os, sys, json, subprocess, itertools, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d56_join as J
ONLY = 'm0,m1,sells,sw,n2,m4'
FN = os.path.join(J.OUT, 'fit.json')
R = json.load(open(FN)) if os.path.exists(FN) else {}
grid = [dict(SPEAKER_XART2_K=str(k), SPEAKER_FFHAND=str(f)) for k in (0.0, 0.2, 0.35, 0.5, 0.7) for f in (0, 1)]
grid += [dict(SPEAKER_XART2_K=str(k), SPEAKER_FFHAND='0', SPEAKER_C1LAG=str(l), V2_JET2=str(j)) for k in (0.2, 0.35) for l in (0.2, 0.4, 0.6, 0.8) for j in (0, 1)]
for env in grid:
    tag = 'D56F_k%s_f%s' % (env['SPEAKER_XART2_K'], env['SPEAKER_FFHAND']) + ('_l%s_j%s' % (env['SPEAKER_C1LAG'], env['V2_JET2']) if 'SPEAKER_C1LAG' in env else '')
    if tag in R: continue
    subprocess.run([sys.executable, 'd46_rend.py', tag], env=dict(os.environ, SUITE_SET='3', ONLY=ONLY, **env), cwd=HERE,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    r = {}
    for p in ('s>f', 's>w'):
        d = J.dist(p, tag); r[p] = dict(rms=d['rms'], level=d['level'])
    r['score'] = sum(v['rms'] + abs(v['level']) / 2 for v in r.values())
    R[tag] = r; json.dump(R, open(FN, 'w'), indent=1)
    print(tag, ' '.join('%s rms %.1f lvl %+.1f' % (p, v['rms'], v['level']) for p, v in r.items() if p != 'score'), 'score %.1f' % r['score'], flush=True)
