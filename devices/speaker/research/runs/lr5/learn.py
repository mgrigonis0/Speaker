"""lr5: her vowels learned from the real women. From the copied postures (lr1/invert.py) of the 9 VocalSet women, each
vowel's posture over its own course (8 points, start to end), the median across all its sung instances. Checked by
leaving one woman out: her vowel frames' shape error (as lr1/diag.py) with the learned course (built from the other 8)
against today's rule target.
    python3 -I learn.py  -> /home/claude/data/lr/her_vowels.pkl, prints the check"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LR1 = os.path.join(HERE, '..', 'lr1'); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, LR1); sys.path.insert(0, PROTO)
SEX = os.environ.get('LR_SEX', 'female')
W = ['female%d' % i for i in range(1, 10)] if SEX == 'female' else ['male%d' % i for i in range(1, 12)]; K = 8


def courses(s):
    """-> [(label, (K, 9) course, the frames' times, the vowel's [a, b])] over the singer's lines (Row line 1, and line 2
    where prepared: '<singer>_l2')"""
    out = []
    for nm in (s, s + '_l2'):
        if os.path.exists('/home/claude/data/lr/inv_%s.pkl' % nm): out += courses1(nm)
    return out


def courses1(s):
    R = pickle.load(open('/home/claude/data/lr/%s.pkl' % s, 'rb')); I = pickle.load(open('/home/claude/data/lr/inv_%s.pkl' % s, 'rb'))
    out = []
    for q in R['ph']:
        m = (I['t'] >= q[2]) & (I['t'] <= q[3])
        if m.sum() < 4: continue
        t = I['t'][m]; x = I['x'][m]; u = (t - q[2]) / (q[3] - q[2]); g = (np.arange(K) + 0.5) / K
        out.append((I['lab'][int(np.argmax(m))], np.stack([np.interp(g, u, x[:, j]) for j in range(x.shape[1])], 1), t, (q[2], q[3])))
    return out


def model(singers):
    D = {}
    for s in singers:
        for lb, c, _, _ in courses(s): D.setdefault(lb, []).append(c)
    return {lb: (np.median(np.array(v), 0), len(v)) for lb, v in D.items()}


def check():
    os.environ['V2_BODY'] = SEX; os.chdir(PROTO)
    import cfg, score as S, invert as IV
    T = S.targets()
    for k, v in {'ao': 'aa', 'ey0': 'eh', 'oy0': 'ow0n', 'er': 'ah', 'uh': 'uw', 'ih': 'ii', 'ae': 'eh'}.items():
        if k not in T and v in T: T[k] = T[v]
    CB = np.load('/home/claude/data/lr/cb_%s.npz' % SEX); X, H = CB['X'], CB['H']
    near = lambda x: int(np.argmin(((X - x) ** 2).sum(1)))
    res = []
    for s in W:
        M = model([w for w in W if w != s]); er, el = [], []
        for nm in (s, s + '_l2'):
          if not os.path.exists('/home/claude/data/lr/inv_%s.pkl' % nm): continue
          R = pickle.load(open('/home/claude/data/lr/%s.pkl' % nm, 'rb')); f0 = R['f0']; sp = R['sp']; nb = sp.shape[1]
          for lb, c, t, (a, b) in courses1(nm):
            if lb not in M: continue
            for ti in t:
                i = int(round(ti / 0.005)); F0 = f0[i]
                if F0 <= 0: continue
                fk = F0 * np.arange(1, int(5000 / F0) + 1); fk = fk[fk >= 150]
                real = 10 * np.log10(sp[i, np.clip(np.round(fk / 12000 * (nb - 1)).astype(int), 0, nb - 1)] + 1e-20)
                base = IV.source_db(fk, F0, SEX) + 20 * np.log10(fk); idx = np.clip(np.round(fk / 10).astype(int), 0, H.shape[1] - 1)
                A = np.c_[np.ones(len(fk)), np.log2(fk)]; P = A @ np.linalg.pinv(A)
                def err(x):
                    d = real - (H[near(x)][idx] + base); r = d - P @ d; return np.sqrt(np.mean(r ** 2))
                u = (ti - a) / (b - a); g = (np.arange(K) + 0.5) / K; cm = M[lb][0]
                xl = np.array([np.interp(u, g, cm[:, j]) for j in range(cm.shape[1])])
                er.append(err(np.array(T[lb], float))); el.append(err(xl))
        res.append((s, np.median(er), np.median(el)))
        print('%s held out: shape error rule %.2f dB, learned from the others: %.2f dB' % res[-1], flush=True)
    print('all: rule %.2f, learned %.2f (median over singers)' % (np.median([r[1] for r in res]), np.median([r[2] for r in res])))


if __name__ == '__main__':
    pickle.dump({lb: v for lb, v in model(W).items()}, open('/home/claude/data/lr/%s_vowels.pkl' % ('her' if SEX == 'female' else 'his'), 'wb'))
    check()
