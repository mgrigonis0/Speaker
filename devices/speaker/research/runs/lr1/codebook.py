"""lr1 stage B (1): a codebook of our own tube per voice: postures x (9 numbers) sampled around every vowel target of
today's model (the d37 prior's spread x 0.7; lips across their range), kept when the tract stays open (narrowest place
above the larynx >= 0.12 cm2: an ee and an oo narrow to about 0.2), each with its transfer |H(f)| (dB) from the engine's own tube (score.frame_areas +
v2.impulse with the d114-calibrated glottal leak), on a 10 Hz grid to 6 kHz.
    V2_BODY=male python3 -I codebook.py N  -> /home/claude/data/lr/cb_<body>.npz"""
import os, sys, json, pickle, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd114')); os.chdir(PROTO)
import cfg, score as S, v2, g_vowels as GV
import d114_fast as FA
BODY = os.environ.get('V2_BODY', 'male')
CAL = pickle.load(open('/home/claude/data/d114/calib.pkl', 'rb'))[BODY]; CR = pickle.load(open('/home/claude/data/d114/calib_%s.pkl' % BODY, 'rb'))
A0 = CAL['share'] * float(np.median([r['a0'] for r in CR]))
GRID = np.arange(0, 6000, 10.0)
VKEYS = [k for k in ('ii', 'ih', 'ey0', 'eh', 'ae', 'ah', 'aa', 'ao', 'ow0n', 'ow1n', 'uh', 'uw', 'er', 'aw0', 'ay0', 'oy0') if k in S.targets()]


def oral_min(x):
    A, L = S.frame_areas(x, 40); return A[int(np.ceil(4.0 / (L / 40))):].min(), A, L


def main(N):
    T = S.targets(); R, mu, Ci, P = GV.prior(GV.REF); C = np.linalg.inv(Ci)
    rng = np.random.default_rng(5); X, H, Ls, K = [], [], [], []
    t0 = time.time()
    # every vowel target itself first
    cand = [(k, np.array(T[k], float)) for k in VKEYS]
    while len(cand) < 4 * N:
        k = VKEYS[rng.integers(len(VKEYS))]; x = np.array(T[k], float)
        x[:7] = x[:7] + rng.multivariate_normal(np.zeros(7), 0.49 * C)
        x[7] = rng.uniform(GV.LIP_H[0], GV.LIP_H[1]); x[8] = np.clip(x[8] + rng.normal(0, 0.3), 0.0, 1.5)
        cand.append((k, x))
    for k, x in cand:
        if len(X) >= N: break
        try:
            am, A, L = oral_min(x)
        except Exception:
            continue
        if not np.isfinite(am) or am < 0.12: continue
        n = int(round(L / 0.4)); A, L = S.frame_areas(x, n)
        o = FA.impulse_leak(v2, A, L, A0)
        f, h = FA.transfer(o[:int(0.12 * v2.FS)] if len(o) > int(0.12 * v2.FS) else o, v2.FS)
        X.append(x); H.append(np.interp(GRID, f, h).astype(np.float32)); Ls.append(L); K.append(k)
        if len(X) % 250 == 0: print(BODY, len(X), '%.0f s' % (time.time() - t0), flush=True)
    np.savez_compressed(os.environ.get('LR_CB_OUT', '/home/claude/data/lr/cb_%s.npz' % BODY), X=np.array(X), H=np.array(H), L=np.array(Ls), K=np.array(K), grid=GRID, a0=A0)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4000)
