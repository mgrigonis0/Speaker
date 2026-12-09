"""lr1 stage B check: how close can our tube get to a real singer's vowels? Per frame, the shape error (dB rms over the
harmonics 0.15-5 kHz, a straight line in log-frequency taken out) for:
  rule    today's vowel target for that phone
  fit     the copied posture (invert.py's path)
  best    the single best codebook posture for that frame alone (no smoothness, no anchor): the tube's floor here
and the copy's mean residual by band (real minus ours, dB): where the tube cannot follow.
    python3 -I diag.py SINGER..."""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, HERE); os.chdir(PROTO)
B = [(150, 500), (500, 1000), (1000, 1600), (1600, 2200), (2200, 2800), (2800, 3500), (3500, 5000)]


def run(singer):
    R = pickle.load(open('/home/claude/data/lr/%s.pkl' % singer, 'rb')); body = R['sex']; os.environ['V2_BODY'] = body
    import cfg, score as S, invert as IV
    T = S.targets()
    for k, v in {'ao': 'aa', 'ey0': 'eh', 'oy0': 'ow0n', 'er': 'ah', 'uh': 'uw', 'ih': 'ii', 'ae': 'eh'}.items():
        if k not in T and v in T: T[k] = T[v]
    CB = np.load('/home/claude/data/lr/cb_%s.npz' % body); X, H = CB['X'], CB['H']
    I = pickle.load(open('/home/claude/data/lr/inv_%s.pkl' % singer, 'rb'))
    # the rule postures: the codebook entry nearest each vowel target (the targets themselves head the codebook)
    near = lambda x: int(np.argmin(((X - x) ** 2).sum(1)))
    f0 = R['f0']; sp = R['sp']; nb = sp.shape[1]; E = {'rule': [], 'fit': [], 'best': []}; RES = []
    for t, x, lb in zip(I['t'], I['x'], I['lab']):
        i = int(round(t / 0.005)); F0 = f0[i]; fk = F0 * np.arange(1, int(5000 / F0) + 1); fk = fk[fk >= 150]
        real = 10 * np.log10(sp[i, np.clip(np.round(fk / 12000 * (nb - 1)).astype(int), 0, nb - 1)] + 1e-20)
        base = IV.source_db(fk, F0, body) + 20 * np.log10(fk); idx = np.clip(np.round(fk / 10).astype(int), 0, H.shape[1] - 1)
        A = np.c_[np.ones(len(fk)), np.log2(fk)]; P = A @ np.linalg.pinv(A)
        def err(h):
            d = real - (h[idx] + base); r = d - P @ d; return np.sqrt(np.mean(r ** 2)), r
        E['rule'].append(err(H[near(np.array(T[lb], float))])[0]); e, r = err(H[near(x)]); E['fit'].append(e)
        d = real[None, :] - (H[:, idx] + base[None, :]); rr = d - d @ P.T; E['best'].append(np.sqrt(np.mean(rr ** 2, 1)).min())
        RES.append([np.mean(r[(fk >= a) & (fk < b)]) if ((fk >= a) & (fk < b)).any() else np.nan for a, b in B])
    print('%s (%s): shape error dB, median: rule %.2f  copy %.2f  best single frame %.2f' % (singer, body, np.median(E['rule']), np.median(E['fit']), np.median(E['best'])))
    print('   copy residual by band (real - ours, dB):', ' '.join('%d-%d %+.1f' % (a, b, v) for (a, b), v in zip(B, np.nanmean(np.array(RES), 0))), flush=True)


if __name__ == '__main__':
    for s in sys.argv[1:]: run(s)
