"""lr1 stage B (2): copy a real singer's vowels into our model's postures, frame by frame (every 10 ms inside each
vowel). For each frame, every codebook posture predicts the spectrum at the sung harmonics:
    our tube |H(k f0)| (codebook) + our source at that pitch (the engine's own flow partials, d114) + radiation
and is scored against the real WORLD envelope at the same harmonics (0.15-5 kHz), after taking out a straight line in
log-frequency from the difference (level and tilt are the source's, which we copy separately; the shape is the
tube's). The path through the frames is the cheapest by Viterbi over each frame's 60 best postures: score + SMOOTH x
the step's size (Mahalanobis, d37 prior) + ANCHOR x the distance to the aligned vowel's target (it stays that vowel).
    python3 -I invert.py SINGER  -> /home/claude/data/lr/inv_<singer>.pkl  {t (s), x (frames x 9), err (dB), err_target}"""
import os, sys, pickle, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
SMOOTH = float(os.environ.get('LR_SMOOTH', '0.3')); ANCHOR = float(os.environ.get('LR_ANCHOR', '0.05')); KB = 60
VKEY = {'IY': 'ii', 'IH': 'ih', 'EY': 'ey0', 'EH': 'eh', 'AE': 'ae', 'AH': 'ah', 'AA': 'aa', 'AO': 'ao', 'OW': 'ow0n',
        'UH': 'uh', 'UW': 'uw', 'ER': 'er', 'AW': 'aw0', 'AY': 'ay0', 'OY': 'oy0'}


def source_db(f, f0, body):
    """our engine's glottal flow partial levels (dB re strongest) at the nearest calibrated pitch, as a function of f"""
    CR = pickle.load(open('/home/claude/data/d114/calib_%s.pkl' % body, 'rb'))
    m = 69 + 12 * np.log2(f0 / 440); best = min(set(r['midi'] for r in CR), key=lambda q: abs(q - m))
    rows = [r for r in CR if r['midi'] == best]
    ug = np.nanmean([r['ugk'] - np.nanmax(r['ugk']) for r in rows], 0); fk = rows[0]['f0'] * np.arange(1, len(ug) + 1)
    ok = np.isfinite(ug); return np.interp(f, fk[ok], ug[ok])


def main(singer):
    R = pickle.load(open('/home/claude/data/lr/%s.pkl' % singer, 'rb')); body = R['sex']
    os.environ['V2_BODY'] = body
    import cfg, score as S, g_vowels as GV
    T = S.targets(); _, mu, Ci, _ = GV.prior(GV.REF)
    FALL = {'ao': 'aa', 'ey0': 'eh', 'oy0': 'ow0n', 'er': 'ah', 'uh': 'uw', 'ih': 'ii', 'ae': 'eh'}
    for k, v in FALL.items():
        if k not in T and v in T: T[k] = T[v]
    CB = np.load('/home/claude/data/lr/cb_%s.npz' % body); X, H, grid = CB['X'], CB['H'], CB['grid']
    W = np.r_[np.diag(Ci), 1 / 0.3 ** 2, 1 / 0.3 ** 2]           # step metric: the prior's precision; lips in their own units
    f0 = R['f0']; sp = R['sp']; FS = 24000; nb = sp.shape[1]
    frames, lab = [], []
    for q in R['ph']:
        if q[0] in VKEY:
            for t in np.arange(q[2] + 0.01, q[3] - 0.01, 0.01):
                i = int(t / 0.005)
                if i < len(f0) and f0[i] > 0: frames.append(i); lab.append(VKEY[q[0]])
    C, I = [], []
    for i, lb in zip(frames, lab):
        F0 = f0[i]; fk = F0 * np.arange(1, int(5000 / F0) + 1); fk = fk[fk >= 150]
        real = 10 * np.log10(sp[i, np.clip(np.round(fk / (FS / 2) * (nb - 1)).astype(int), 0, nb - 1)] + 1e-20)
        base = source_db(fk, F0, body) + 20 * np.log10(fk)
        idx = np.clip(np.round(fk / 10).astype(int), 0, len(grid) - 1)
        d = real[None, :] - (H[:, idx] + base[None, :])                # codebook x harmonics
        A = np.c_[np.ones(len(fk)), np.log2(fk)]; P = A @ np.linalg.pinv(A)
        res = d - d @ P.T; cost = np.sqrt(np.mean(res ** 2, 1))
        xa = np.array(T[lb], float); dv = X[:, :7] - xa[:7]
        cost = cost + ANCHOR * np.einsum('ij,jk,ik->i', dv, Ci, dv)
        top = np.argsort(cost)[:KB]; C.append(cost[top]); I.append(top)
    n = len(frames); acc = C[0].copy(); back = []
    for k in range(1, n):
        a, b = X[I[k - 1]], X[I[k]]
        step = np.sqrt((((a[:, None, :] - b[None, :, :]) ** 2) * W).sum(-1))
        gap = frames[k] - frames[k - 1] > 3                            # a new vowel: no smoothness across the consonant
        tot = acc[:, None] + (0.0 * step if gap else SMOOTH * step)
        back.append(np.argmin(tot, 0)); acc = tot.min(0) + C[k]
    j = int(np.argmin(acc)); path = [j]
    for k in range(n - 1, 0, -1): j = back[k - 1][j]; path.append(j)
    path = path[::-1]; sel = [I[k][path[k]] for k in range(n)]
    err = [C[k][path[k]] for k in range(n)]
    # the same score for each frame's own vowel target (today's rule) as a comparison
    out = dict(t=np.array(frames) * 0.005, x=X[sel], err=np.array(err), lab=lab, singer=singer, sex=body)
    pickle.dump(out, open('/home/claude/data/lr/inv_%s.pkl' % singer, 'wb'))
    print(singer, 'frames %d, fit error median %.2f dB' % (n, np.median(err)), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
