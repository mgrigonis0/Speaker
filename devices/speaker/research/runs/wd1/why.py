"""wd1: what in our tone makes it far from real singers. Our Row render is taken apart (WORLD) and one property at a time is replaced by the real
singers' average, put back together and measured with near.py. python3 why.py SEX RENDER.wav OUTDIR"""
import os, sys, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import near as NR, pyworld as pw, soundfile as sf, scipy.signal as ss, scipy.ndimage as nd
SR = 44100; FFT = 2048; D = NR.D
def ana(x, sr, a=None, b=None):
    if a is not None: x = x[int(a * sr):int(b * sr)]
    x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: g = np.gcd(sr, SR); x = ss.resample_poly(x, SR // g, sr // g)
    x = np.ascontiguousarray(x, float); f0, t = pw.harvest(x, SR, f0_floor=90., f0_ceil=700.); return f0, pw.cheaptrick(x, f0, t, SR, fft_size=FFT), pw.d4c(x, f0, t, SR, fft_size=FFT)
def lab5(ph, n, t0=0.):
    L = np.array([''] * n, dtype='U4'); t = np.arange(n) * .005
    for p, _, a, b, _c in ph: L[(t >= a - t0) & (t < b - t0)] = p
    return L
def refs(sex):
    c = D + 'why_%s.npz' % sex
    if not os.path.exists(c):
        O = {}
        for j in sorted(glob.glob(D + 'd105/vs_%s*_straight.json' % sex)):
            d = json.load(open(j)); p = d['phrases'][0]; x, sr = sf.read(d['take']['f']); f0, S, A = ana(x, sr, p['t0'], p['t1']); n = d['take']['singer']
            O[n + '_f'] = f0.astype(np.float32); O[n + '_s'] = (10 * np.log10(S + 1e-14)).astype(np.float32); O[n + '_a'] = A.astype(np.float32); O[n + '_l'] = lab5(p['ph'], len(f0), p['t0'])
        np.savez(c, **O)
    z = np.load(c); return {k[:-2]: {q: z[k[:-2] + '_' + q] for q in 'fsal'} for k in z.files if k.endswith('_f')}
def norm(S, v): return S - np.median(S[v][:, 5:370].mean(1))                 # level of the voiced frames, 0.1-8 kHz
def main(sex, f, out):
    os.makedirs(out, exist_ok=True); R = refs(sex); x, sr = sf.read(f); f0, S, A = ana(x, sr); S = 10 * np.log10(S + 1e-14); L = lab5(NR.align(f), len(f0)); v = f0 > 0; S = norm(S, v)
    for r in R.values(): r['s'] = norm(r['s'], r['f'] > 0)
    sm = lambda e, w=6: nd.uniform_filter1d(e, w, axis=-1); V = {}
    def put(k, S1=None, A1=None, f1=None): V[k] = (f0 if f1 is None else f1, S if S1 is None else S1, A if A1 is None else A1)
    put('0_same')
    # one fixed tone curve for the whole song
    loud = lambda S, v: v & (S[:, 5:370].mean(1) > np.percentile(S[v][:, 5:370].mean(1), 30))
    eq = np.mean([r['s'][loud(r['s'], r['f'] > 0)].mean(0) for r in R.values()], 0) - S[loud(S, v)].mean(0); eq = sm(eq, 24); put('1_one_curve', S + eq); np.save(out + '/eq.npy', eq)
    # each sound's average tone replaced by the real average of that sound (keeps our movement)
    def bysound(names, cons=None):
        d = np.zeros_like(S)
        for p in set(L):
            if not p: continue
            if cons is not None and (p in VOW) == cons: continue
            m = [R[n]['s'][R[n]['l'] == p] for n in names]; m = [q.mean(0) for q in m if len(q) > 3]
            if m: d[L == p] = np.mean(m, 0) - S[L == p].mean(0)
        return S + sm(nd.gaussian_filter1d(d, 3, axis=0), 5)
    from phsets import VOW
    put('2_each_sound', bysound(list(R))); put('3_vowels_only', bysound(list(R), False)); put('4_cons_only', bysound(list(R), True)); one = sorted(R)[4]; put('5_each_sound_one_singer', bysound([one]))
    a = np.mean([np.log(np.clip(r['a'][r['f'] > 0], 1e-4, 1)).mean(0) for r in R.values()], 0) - np.log(np.clip(A[v], 1e-4, 1)).mean(0); A1 = A.copy(); A1[v] = np.clip(np.exp(np.log(np.clip(A[v], 1e-4, 1)) + a), 1e-5, 1); put('6_breath', None, A1)
    put('7_each_sound_breath', V['2_each_sound'][1], A1)
    fs = []
    for k, (f1, S1, A2) in V.items():
        y = pw.synthesize(f1.astype(float), np.ascontiguousarray(10 ** (S1 / 10), float), np.ascontiguousarray(A2, float), SR); w = '%s/%s.wav' % (out, k); sf.write(w, .8 * y / np.abs(y).max(), SR); json.dump(json.load(open(f[:-4] + '.ph.json')), open(w[:-4] + '.ph.json', 'w')); fs.append(w)
    NR.near(sex, [f] + fs)
if __name__ == '__main__': main(*sys.argv[1:4])
