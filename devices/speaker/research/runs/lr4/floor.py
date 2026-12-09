"""lr4: what in the man's tube keeps 1.6-3.5 kHz empty? Under one anatomy setting (env), a codebook of N postures
(lr1/codebook.py with LR_CB_OUT), then for real men (VocalSet Row, lr1/prep.py) every vowel frame's best single posture
(the tube's floor) and the residual by band (real minus ours, the shape after a straight line in log-frequency is taken
out). A setting that lowers the floor and flattens the 1.6-3.5 kHz hump is the part that limits him.
    V2_BODY=male [ENV...] python3 -I floor.py TAG N  -> prints a line, floor_<TAG>.json"""
import os, sys, json, pickle, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LR1 = os.path.join(HERE, '..', 'lr1')
B = [(150, 500), (500, 1000), (1000, 1600), (1600, 2200), (2200, 2800), (2800, 3500), (3500, 5000)]
SINGERS = ['male1', 'male3', 'male8', 'male2']


def main(tag, N):
    out_cb = '/home/claude/data/lr/cb4_%s.npz' % tag
    if not os.path.exists(out_cb):
        env = dict(os.environ, V2_BODY='male', LR_CB_OUT=out_cb)
        subprocess.run([sys.executable, '-I', os.path.join(LR1, 'codebook.py'), str(N)], env=env, check=True, capture_output=True)
    sys.path.insert(0, LR1); import invert as IV
    CB = np.load(out_cb); H = CB['H']; E, RES = [], []
    for s in SINGERS:
        R = pickle.load(open('/home/claude/data/lr/%s.pkl' % s, 'rb')); f0 = R['f0']; sp = R['sp']; nb = sp.shape[1]
        for q in R['ph']:
            if q[0] not in IV.VKEY: continue
            for t in np.arange(q[2] + 0.02, q[3] - 0.02, 0.03):
                i = int(t / 0.005)
                if i >= len(f0) or f0[i] <= 0: continue
                F0 = f0[i]; fk = F0 * np.arange(1, int(5000 / F0) + 1); fk = fk[fk >= 150]
                real = 10 * np.log10(sp[i, np.clip(np.round(fk / 12000 * (nb - 1)).astype(int), 0, nb - 1)] + 1e-20)
                base = IV.source_db(fk, F0, 'male') + 20 * np.log10(fk); idx = np.clip(np.round(fk / 10).astype(int), 0, H.shape[1] - 1)
                A = np.c_[np.ones(len(fk)), np.log2(fk)]; P = A @ np.linalg.pinv(A)
                d = real[None, :] - (H[:, idx] + base[None, :]); r = d - d @ P.T; e = np.sqrt(np.mean(r ** 2, 1)); j = int(np.argmin(e))
                E.append(e[j]); RES.append([np.mean(r[j][(fk >= a) & (fk < b)]) if ((fk >= a) & (fk < b)).any() else np.nan for a, b in B])
    res = np.nanmean(np.array(RES), 0); out = dict(tag=tag, floor=float(np.median(E)), res=res.tolist())
    json.dump(out, open(os.path.join(HERE, 'floor_%s.json' % tag), 'w'))
    print('%-14s floor %.2f dB | residual %s' % (tag, out['floor'], ' '.join('%d-%d:%+.1f' % (a, b, v) for (a, b), v in zip(B, res))), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
