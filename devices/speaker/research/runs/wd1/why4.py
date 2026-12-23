"""wd1: our own tone with its frequency axis stretched (all resonances up or down), against near.py. python3 why4.py SEX RENDER.wav OUTDIR"""
import sys, os, json, numpy as np
import why as W, near as NR, soundfile as sf, pyworld as pw
sex, f, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); SR = W.SR; x, sr = sf.read(f); f0, S, A = W.ana(x, sr); S = 10 * np.log10(S + 1e-14); ph = NR.align(f); B = np.arange(S.shape[1], dtype=float); fs = []
for r in (.84, .88, .92, .96, 1.04, 1.08, 1.12):
    i = np.clip(B / r, 0, S.shape[1] - 1.001); k = i.astype(int); u = i - k; S1 = S[:, k] * (1 - u) + S[:, k + 1] * u
    y = pw.synthesize(f0, np.ascontiguousarray(10 ** (S1 / 10), float), np.ascontiguousarray(A, float), SR); w_ = '%s/x%.2f.wav' % (out, r); sf.write(w_, .8 * y / np.abs(y).max(), SR); json.dump(ph, open(w_[:-4] + '.ph.json', 'w')); fs.append(w_)
NR.near(sex, fs)
