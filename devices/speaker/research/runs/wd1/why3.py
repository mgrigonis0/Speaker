"""wd1: our own tone made sharper or calmer (WORLD), against near.py. python3 why3.py SEX RENDER.wav OUTDIR"""
import sys, os, json, numpy as np
import why as W, near as NR, soundfile as sf, pyworld as pw, scipy.ndimage as nd
sex, f, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); SR = W.SR; x, sr = sf.read(f); f0, S, A = W.ana(x, sr); S = W.norm(10 * np.log10(S + 1e-14), f0 > 0); ph = NR.align(f)
g = lambda S, w: nd.gaussian_filter1d(S, w, axis=0); q = lambda S, w: nd.gaussian_filter1d(S, w, axis=1); D = lambda w: S - q(S, w); w = np.clip((np.arange(S.shape[1]) * 44100 / 2048 - 700) / 600, 0, 1)
eq = np.load(NR.D + 'why_f/eq.npy') if sex == 'female' else 0
V = dict(a_same=S, b_sharp125=S + .25 * D(40), c_sharp150=S + .5 * D(40), d_sharp200=S + D(40), e_sharp150_above1k=S + .5 * w * D(40), f_calm=g(S, 4), g_calm_sharp=g(S + .5 * D(40), 4), h_sharp_fine=S + .5 * D(15), i_sharp150_curve=S + .5 * D(40) + eq)
fs = []
for k, S1 in V.items():
    y = pw.synthesize(f0, np.ascontiguousarray(10 ** (S1 / 10), float), np.ascontiguousarray(A, float), SR); w_ = '%s/%s.wav' % (out, k); sf.write(w_, .8 * y / np.abs(y).max(), SR); json.dump(ph, open(w_[:-4] + '.ph.json', 'w')); fs.append(w_)
NR.near(sex, fs)
