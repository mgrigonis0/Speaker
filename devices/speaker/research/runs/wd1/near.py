"""wd1: how far each of our sounds is from real singers singing the same song. WavLM frames of our first line of Row; each frame's mean cosine distance
to its 4 nearest frames (layers 14-16: chosen because they side best with the user's past choices, near_layers.py) in the real takes of the same sex; the same for each real singer against the others. z = (ours - real mean) / real sd.
Real singers never seen differ from each other by about z 0 +- 1, so a sound with z 4 is outside what people do.
python3 near.py SEX FILE.. (row renders)   first call builds the cache of the real takes.   import: near(sex, files)"""
import os, sys, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lr8')); D = '/home/claude/data/'
import torch, scipy.signal as ss, soundfile as sf
from transformers import WavLMModel
TH = int(os.environ.get('NEAR_THREADS', '2')); LAY = [6, 14, 15, 16]; K = 4; ROW1 = 'row row row your boat gently down the stream'; _M = None
def feat(f, seg=None):
    global _M; torch.set_num_threads(TH)
    if _M is None: _M = WavLMModel.from_pretrained(D + 'm/wavlm').eval(); _M.encoder.layers = _M.encoder.layers[:max(LAY)]
    x, sr = sf.read(f); x = x.mean(1) if x.ndim > 1 else x
    if seg: x = x[int(seg[0] * sr):int(seg[1] * sr)]
    g = np.gcd(sr, 16000); x = ss.resample_poly(x, 16000 // g, sr // g); x = (x - x.mean()) / (x.std() + 1e-7)
    with torch.inference_mode(): H = _M(torch.tensor(x[None], dtype=torch.float32), output_hidden_states=True).hidden_states
    A = np.stack([H[i][0].numpy() for i in LAY]); return (A / np.linalg.norm(A, axis=-1, keepdims=True)).astype(np.float32)
def lab(ph, n, t0=0.):
    L = np.array([''] * n, dtype='U4'); t = np.arange(n) * .02 + .0125
    for p, _, a, b, _c in ph: L[(t >= a - t0) & (t < b - t0)] = p
    return L
def real(sex):
    c = D + 'near_%s.npz' % sex
    if not os.path.exists(c):
        O = {}
        for j in sorted(glob.glob(D + 'd105/vs_%s*_straight.json' % sex)):
            d = json.load(open(j)); p = d['phrases'][0]; A = feat(d['take']['f'], (p['t0'], p['t1'])); n = d['take']['singer']; O[n + '_f'] = A; O[n + '_l'] = lab(p['ph'], A.shape[1], p['t0'])
            O[n + '_e'] = np.array([[q[3] for q in p['ph'] if q[1] == 8][-1] - p['t0']]); print(n, A.shape, flush=True)
        np.savez(c, **O)
    z = np.load(c); return {k[:-2]: (z[k], z[k[:-2] + '_l'], float(z[k[:-2] + '_e'][0])) for k in z.files if k.endswith('_f')}
def knn(A, B):                                                         # layers x frames
    return np.stack([1 - np.partition(a @ b.T, -K, 1)[:, -K:].mean(1) for a, b in zip(A, B)])
def per(d, L): return {p: d[:, L == p].mean(1) for p in sorted(set(L)) if p}
def base(sex, R):
    c = D + 'near_loo_%s.npz' % sex
    if not os.path.exists(c):
        O = {}
        for s in R:
            A, L, e = R[s]; n = int(e / .02); O[s + '_d'] = knn(A[:, :n], np.concatenate([R[q][0] for q in R if q != s], 1)); O[s + '_l'] = L[:n]
        np.savez(c, **O)
    z = np.load(c); return {s: (z[s + '_d'], z[s + '_l']) for s in R}
def align(f):
    import re, align_local as AL
    j = f[:-4] + '.ph.json'
    if not os.path.exists(j):
        x, sr = sf.read(f); pw = [(i, [re.sub(r'\d', '', p) for p in AL.AL.LY.pron(u)]) for i, u in enumerate(ROW1.split())]
        al = AL.AL.align(ss.resample_poly(x, 16000, sr) if sr != 16000 else x, [p for _, q in pw for p in q]); wid = [i for i, q in pw for p in q]
        json.dump([[p, w, a, b, c] for (p, a, b, c), w in zip(al, wid)], open(j, 'w'))
    return json.load(open(j))
def near(sex, files, show=True, exclude=()):
    R = real(sex); B = base(sex, R); P = {s: per(*B[s]) for s in B}; ph = sorted({p for q in P.values() for p in q}); ref = np.concatenate([R[s][0] for s in R if s not in exclude], 1)
    M = {p: np.array([P[s][p] for s in P if p in P[s]]) for p in ph}; T = np.array([B[s][0][:, B[s][1] != ''].mean(1) for s in B]); out = []
    for f in files:
        A = feat(f); L = lab(align(f), A.shape[1]); d = knn(A, ref); q = per(d, L); z = {p: (q[p] - M[p].mean(0)) / M[p].std(0) for p in ph if p in q}; raw = d[:, L != ''].mean(1); zt = (raw - T.mean(0)) / T.std(0); out.append((zt, z, raw / T.mean(0)))
        if show: print('%-28s all ' % '/'.join(f.split('/')[-2:])[-28:] + ' '.join('%5.1f' % v for v in zt) + ' | x real %.3f |' % (raw / T.mean(0))[1:].mean() + ' '.join('%s %.1f' % (p, z[p][1:].mean()) for p in sorted(z, key=lambda p: -z[p][1:].mean())), flush=True)
    return out
if __name__ == '__main__': near(sys.argv[1], sys.argv[2:])
