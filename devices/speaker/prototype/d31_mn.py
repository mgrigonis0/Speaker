"""d31: "home" heard as "hone". What separates the men's vowel + m from vowel + n (word-final), and where ours is.
Per token (vowel, nasal):
  F2_end F3_end   median F2 / F3 over the vowel's last 20 ms;  dF2 = F2_end - F2 at the vowel's 50 %
  m_cent          murmur spectral centroid 0.2-4 kHz (middle 60 % of the nasal)
  m_lo m_mid m_hi murmur band levels 0.2-0.6 / 0.8-1.4 / 1.5-2.5 kHz re the murmur's 0.2-4 kHz level (dB)
  m_lvl           murmur level re the vowel's middle (dB)
  m_dip           the frequency of the deepest spectral valley 0.6-3 kHz in the murmur (antiresonance)
python3 d31_mn.py men [spoken|sung] [ow|all]  /  ours TAG WAV V0 V1 N1 (vowel start, nasal start, nasal end)"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd31')
FEATS = ('F2_end', 'F3_end', 'dF2', 'm_cent', 'm_lo', 'm_mid', 'm_hi', 'm_lvl', 'm_dip')


def spec(x, sr, a, b):
    seg = x[int(a * sr):int(b * sr)]
    n = 1 << int(np.ceil(np.log2(max(len(seg), 256)))); S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n)) ** 2
    return np.fft.rfftfreq(n, 1 / sr), S


def measure(x, sr, va, vb, na, nb):
    if vb - va < 0.06 or nb - na < 0.04: return None
    S = parselmouth.Sound(x, sr); F = S.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    g = lambda k, a, b: float(np.nanmedian([F.get_value_at_time(k, u) for u in np.arange(a, b, 0.002)]))
    r = dict(F2_end=g(2, vb - 0.02, vb), F3_end=g(3, vb - 0.02, vb)); r['dF2'] = r['F2_end'] - g(2, va + 0.45 * (vb - va), va + 0.55 * (vb - va))
    a, b = na + 0.2 * (nb - na), nb - 0.2 * (nb - na); f, P = spec(x, sr, a, b)
    band = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].mean() + 1e-20)
    m = (f >= 200) & (f <= 4000); r['m_cent'] = float((P[m] * f[m]).sum() / P[m].sum()); ref = band(200, 4000)
    r['m_lo'], r['m_mid'], r['m_hi'] = band(200, 600) - ref, band(800, 1400) - ref, band(1500, 2500) - ref
    fv, Pv = spec(x, sr, va + 0.4 * (vb - va), va + 0.6 * (vb - va))
    r['m_lvl'] = 10 * np.log10(P[m].sum() / (b - a) + 1e-20) - 10 * np.log10(Pv[(fv >= 200) & (fv <= 4000)].sum() / (0.2 * (vb - va)) + 1e-20)
    Ld = 10 * np.log10(P + 1e-20); k = np.convolve(Ld, np.ones(9) / 9, 'same'); w = (f >= 600) & (f <= 3000)
    r['m_dip'] = float(f[w][np.argmin(k[w])])
    return r


def men(mode, vset):
    import refs
    V = ('ow',) if vset == 'ow' else ('ow', 'ay', 'iy', 'ey', 'aa', 'ah', 'ih', 'eh', 'uw', 'ao', 'ae', 'aw', 'uh', 'er')
    out = {'m': [], 'n': []}
    for nas in ('m', 'n'):
        for v in V:
            c = 0
            for tok, k in refs.find_phones([v, nas], mode=mode):
                ph = tok['phones']
                if k + 2 != len(ph): continue                 # word-final nasal
                if c >= (150 if vset == 'ow' else 25): break
                try:
                    x, sr, t0 = refs.load(tok, pad=0.1)
                    r = measure(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][0] - t0, ph[k + 1][1] - t0)
                except Exception: r = None
                if r and all(np.isfinite(r[q]) for q in FEATS): r['word'] = tok['word']; r['v'] = v; out[nas].append(r); c += 1
    for nas in out:
        A = np.array([[r[q] for q in FEATS] for r in out[nas]])
        print(mode, vset, nas, 'n', len(A), ' '.join('%s %.0f' % (q, v) for q, v in zip(FEATS, np.median(A, 0))), flush=True)
    key = '%s_%s' % (mode, vset); json.dump(out, open(os.path.join(OUT, 'mn_men_%s.json' % key), 'w'), indent=0); model(key)


def model(key):
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    d = json.load(open(os.path.join(OUT, 'mn_men_%s.json' % key)))
    X = np.array([[r[q] for q in FEATS] for s in ('m', 'n') for r in d[s]]); y = np.array([0] * len(d['m']) + [1] * len(d['n']))
    M = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=2000))
    print('cv (m vs n) %.3f' % cross_val_score(M, X, y, cv=5).mean()); M.fit(X, y)
    print('weights (+ = toward n):', ', '.join('%s %+.2f' % (q, c) for q, c in sorted(zip(FEATS, M[-1].coef_[0]), key=lambda z: -abs(z[1]))))
    print('alone:', ', '.join('%s %.2f' % (q, cross_val_score(make_pipeline(StandardScaler(), LogisticRegression()), X[:, [i]], y, cv=5).mean()) for i, q in enumerate(FEATS)))
    return M


if __name__ == '__main__':
    if sys.argv[1] == 'men': men(sys.argv[2], sys.argv[3])
    else:
        from scipy.io import wavfile
        sr, x = wavfile.read(sys.argv[3]); x = x.astype(float) / 32768
        r = measure(x, sr, *map(float, sys.argv[4:8]))
        out = []
        for key in sys.argv[8:] or ['spoken_ow']:
            M = model(key) if False else None
        print(sys.argv[2], ' '.join('%s %.0f' % (q, r[q]) for q in FEATS))
