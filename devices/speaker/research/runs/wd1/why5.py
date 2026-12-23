"""wd1: our tone with its resonances moved to where the real singers' median ones are (frequency axis bent frame by frame), all or only one of them,
against near.py; and real one-singer tone as the ceiling. python3 why5.py SEX RENDER.wav OUTDIR"""
import sys, os, json, glob, numpy as np
sex, f, out = sys.argv[1:4]; sys.argv = ['x', sex]
import why as W, near as NR, formants as FM, soundfile as sf, pyworld as pw
os.makedirs(out, exist_ok=True); SR = W.SR; x, sr = sf.read(f); f0, S, A = W.ana(x, sr); S = 10 * np.log10(S + 1e-14); ph = NR.align(f); q = FM.tr(f, ph); m = FM.m; n = len(f0); t = np.arange(n) * .005; nb = S.shape[1]; hz = np.arange(nb) * SR / 2048
T = np.array([a + (b - a) * c for _, _, a, b, _c in ph for c in (.2, .5, .8)]); Q = q.reshape(-1, 4); M = m.reshape(-1, 4); keep = np.repeat([p[0] not in 'S T D B JH DH M'.split() for p in ph], 3) & np.isfinite(Q).all(1) & np.isfinite(M).all(1)
def warp(ks, amt=1.):
    lr = np.zeros((n, 4)); qq = np.zeros((n, 4))
    for k in range(4): qq[:, k] = np.interp(t, T[keep], Q[keep, k]); lr[:, k] = np.interp(t, T[keep], np.clip(np.log(M[keep, k] / Q[keep, k]), -.35, .35)) * amt * (k in ks)
    S1 = np.empty_like(S)
    for i in range(n):
        src = np.r_[0, qq[i], max(5500, qq[i, 3] + 900), SR / 2]; dst = np.r_[0, qq[i] * np.exp(lr[i]), max(5500, qq[i, 3] + 900), SR / 2]; dst = np.maximum.accumulate(dst + np.arange(7) * 1e-3)
        S1[i] = np.interp(np.interp(hz, dst, src), hz, S[i])
    return S1
V = dict(a_same=S, b_all=warp((0, 1, 2, 3)), c_F1=warp((0,)), d_F2=warp((1,)), e_F3=warp((2,)), f_F12=warp((0, 1)), g_F3x15=warp((2,), 1.5)); fs = []
for k, S1 in V.items():
    y = pw.synthesize(f0, np.ascontiguousarray(10 ** (S1 / 10), float), np.ascontiguousarray(A, float), SR); w_ = '%s/%s.wav' % (out, k); sf.write(w_, .8 * y / np.abs(y).max(), SR); json.dump(ph, open(w_[:-4] + '.ph.json', 'w')); fs.append(w_)
NR.near(sex, fs)
