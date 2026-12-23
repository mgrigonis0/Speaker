"""wd2: words (log p / token), distance and tone on the practice lines under several conditions side by side. python3 cond.py SEX BASEFILE COND.json [LINES]
COND: {"name": {"env": {..}, "tr": st, "slow": k, "x": {..}}, ..}; the first is the base; four workers"""
import subprocess, json, sys, os, queue, threading, numpy as np
sex, basef, C = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); K = sys.argv[4].split(',') if len(sys.argv) > 4 else ['d%d' % i for i in range(1, 17)]
env = dict(os.environ, OMP_NUM_THREADS='1', NEAR_THREADS='1', WK_LINES='d4', **dict(p.split('=', 1) for p in open(basef).read().split() if '=' in p))
W = [subprocess.Popen([sys.executable, 'worker.py', sex, 'row4'], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for _ in range(4)]; [w.stdout.readline() for w in W]
q = queue.Queue(); [q.put((n, k)) for k in K for n in C]; R = {}
def th(w):
    while True:
        try: n, k = q.get_nowait()
        except queue.Empty: w.stdin.close(); return
        w.stdin.write(json.dumps(dict(C[n], norow=1, lines=[k])) + '\n'); w.stdin.flush(); r = json.loads(w.stdout.readline()); R[n, k] = (r['w'][0], np.mean(r['d'][0][1:]), r['tone'][0]) if 'd' in r else print(n, k, r) or (np.nan,) * 3
T = [threading.Thread(target=th, args=(w,)) for w in W]; [t.start() for t in T]; [t.join() for t in T]
b = next(iter(C)); B = np.array([R[b, k] for k in K])
for n in C:
    A = np.array([R[n, k] for k in K]); d = A[:, 0] - B[:, 0]
    print('%-22s words %.2f  %+.2f ~ %.2f   near %+.1f %%   tone %.1f | %s' % (n, np.nanmean(A[:, 0]), np.nanmean(d), np.nanstd(d) / len(K) ** .5, 100 * np.nanmean(A[:, 1] / B[:, 1] - 1), np.nanmean(A[:, 2]), ' '.join('%+.1f' % v for v in d)), flush=True)
