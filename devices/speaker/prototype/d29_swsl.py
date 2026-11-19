"""d29: what separates the men's s+w from s+l before a front vowel ("sweet" vs "sleet"), and where ours falls.
Per token (s, sonorant, vowel), from voice onset after the s (Praat pitch):
  F1_on F2_on F3_on   median formants over the first 25 ms of voicing (Burg, 5 formants to 5 kHz)
  d32_on               F3 - F2 at onset, Bark
  F2_min F3_son        F2 minimum / F3 at that moment, within the sonorant (to its label end + 20 ms)
  rise                 0.1-5 kHz level 25 ms after voice onset minus at onset (dB): how abrupt the voicing comes in
  slope                largest 5 ms level step in the first 50 ms of voicing (dB)
  vson                 ms from voice onset to F2 half-way between its sonorant extreme and the vowel's middle
  scent                s centroid 1.5-7.5 kHz, last 40 ms of the s
  son_lvl              sonorant (voice onset .. +25 ms) level re the vowel's middle (dB)
python3 d29_swsl.py men [sung]   -> research/runs/d29/swsl_men[_sung].json (+ a logistic model of w vs l)
python3 d29_swsl.py ours TAG     -> scores of ours (renders/d28 or d29 sw / sells lines)"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd29'); os.makedirs(OUT, exist_ok=True)
FRONT = ('iy', 'ih', 'ey', 'eh', 'ae')
FEATS = ('F1_on', 'F2_on', 'F3_on', 'd32_on', 'F2_min', 'F3_son', 'rise', 'slope', 'vson', 'scent', 'son_lvl')


def bark(f): return 26.81 * f / (1960 + f) - 0.53


def lvl(x, sr, t, w=0.005):
    s = x[max(int((t - w) * sr), 0):max(int((t + w) * sr), 1)]; return 10 * np.log10(np.mean(s ** 2) + 1e-14)


def measure(x, sr, s0, s1, b, va, vb):
    """s0 s1: the s; b: the sonorant's (label / event) end; va vb: the vowel"""
    from scipy.signal import butter, sosfiltfilt
    S = parselmouth.Sound(x, sr)
    P = S.to_pitch(time_step=0.002, pitch_floor=60, pitch_ceiling=500)
    t = np.arange(s1 - 0.03, b + 0.08, 0.002)
    von = next((u for u in t if (P.get_value_at_time(u) or 0) > 0 and P.get_value_at_time(u) == P.get_value_at_time(u)), None)
    if von is None or von > b + 0.03: return None
    F = S.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    fm = lambda k, a_, b_: float(np.nanmedian([F.get_value_at_time(k, u) for u in np.arange(a_, b_, 0.002)]))
    r = dict(F1_on=fm(1, von, von + 0.025), F2_on=fm(2, von, von + 0.025), F3_on=fm(3, von, von + 0.025))
    r['d32_on'] = bark(r['F3_on']) - bark(r['F2_on'])
    tt = np.arange(von, b + 0.02, 0.002); f2 = np.array([F.get_value_at_time(2, u) for u in tt])
    if not np.isfinite(f2).any(): return None
    k = int(np.nanargmin(f2)); r['F2_min'] = float(f2[k]); r['F3_son'] = float(F.get_value_at_time(3, tt[k]) or np.nan)
    xl = sosfiltfilt(butter(4, [100, 5000], 'bandpass', fs=sr, output='sos'), x)
    r['rise'] = lvl(xl, sr, von + 0.025) - lvl(xl, sr, von + 0.0025)
    L = [lvl(xl, sr, u, 0.0025) for u in np.arange(von, von + 0.05, 0.005)]; r['slope'] = float(np.max(np.diff(L)))
    fv = fm(2, va + 0.4 * (vb - va), va + 0.6 * (vb - va))
    t2 = np.arange(von, vb, 0.002); g = np.array([F.get_value_at_time(2, u) for u in t2])
    ext = r['F2_min'] if fv > r['F2_min'] else float(np.nanmax(g[:max(k, 1) + 1]))
    mid = 0.5 * (ext + fv)
    up = [j for j in range(len(t2)) if np.isfinite(g[j]) and t2[j] >= tt[k] and ((g[j] - mid) * np.sign(fv - ext) > 0)]
    r['vson'] = (t2[up[0]] - von) * 1000 if up else np.nan
    xs = sosfiltfilt(butter(4, [300, min(7500, sr / 2 - 200)], 'bandpass', fs=sr, output='sos'), x)
    seg = xs[int((s1 - 0.04) * sr):int(s1 * sr)]; Sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr); m = (f >= 1500) & (f <= 7500); r['scent'] = float((Sp[m] * f[m]).sum() / Sp[m].sum())
    r['son_lvl'] = 10 * np.log10(np.mean(xl[int(von * sr):int((von + 0.025) * sr)] ** 2) + 1e-14) - \
                   10 * np.log10(np.mean(xl[int((va + 0.4 * (vb - va)) * sr):int((va + 0.6 * (vb - va)) * sr)] ** 2) + 1e-14)
    r['von_ms'] = (von - s1) * 1000
    return r


def men(mode='spoken'):
    import refs
    if os.environ.get('REFS_INDEX'): refs.INDEX = os.environ['REFS_INDEX']
    out = {'w': [], 'l': []}
    for son in ('w', 'l'):
        seen = 0
        for tok, k in refs.find_phones(['s', son], mode=mode):
            ph = tok['phones']
            if k + 2 >= len(ph) or (ph[k + 2][2] not in FRONT and not os.environ.get('SWSL_ALLV')): continue
            if len(out[son]) >= 150: break
            try: x, sr, t0 = refs.load(tok, pad=0.1)
            except Exception: continue
            try: r = measure(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][1] - t0, ph[k + 2][0] - t0, ph[k + 2][1] - t0)
            except Exception: r = None
            if r and all(np.isfinite(r[f]) for f in FEATS):
                r['word'] = tok['word']; r['src'] = tok['src']; out[son].append(r)
    for son in out:
        A = np.array([[r[f] for f in FEATS] for r in out[son]])
        print(mode, son, 'n', len(A), ' '.join('%s %.0f' % (f, v) if abs(v) > 20 else '%s %.2f' % (f, v) for f, v in zip(FEATS, np.median(A, 0))), flush=True)
    mode = mode + ('_allv' if os.environ.get('SWSL_ALLV') else '')
    json.dump(out, open(os.path.join(OUT, 'swsl_men_%s.json' % mode), 'w'), indent=0)
    model(mode)


def model(mode='spoken', feats=FEATS):
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    d = json.load(open(os.path.join(OUT, 'swsl_men_%s.json' % mode)))
    X = np.array([[r[f] for f in feats] for s in ('w', 'l') for r in d[s]]); y = np.array([0] * len(d['w']) + [1] * len(d['l']))
    M = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=2000))
    print('cv accuracy (w vs l)', np.round(cross_val_score(M, X, y, cv=5).mean(), 3))
    M.fit(X, y); co = M[-1].coef_[0]
    print('weights (+ = toward l):', ', '.join('%s %+.2f' % (f, c) for f, c in sorted(zip(feats, co), key=lambda q: -abs(q[1]))))
    for f in feats:   # one cue alone
        Xi = X[:, [feats.index(f)]]; print('  %-7s alone cv %.2f' % (f, cross_val_score(make_pipeline(StandardScaler(), LogisticRegression()), Xi, y, cv=5).mean()))
    return M


def ours(tag, d='d28', mode='spoken'):
    from scipy.io import wavfile
    import lines as LN, lyrics as LY, score as SC, v2, d28_sw as D
    M = model(mode)
    res = {}
    for name, (T, N) in (('sells', LN.LINES['sells']), ('sw', D.LINES['sw'])):
        fn = os.path.join(HERE, '..', 'renders', d, '%s_%s.wav' % (name, tag))
        if not os.path.exists(fn): continue
        sr, x = wavfile.read(fn); x = x.astype(float) / 32768
        ev = SC.build(LY.parse(T, N), v2.CPS)['events']
        for i, e in enumerate(ev[:-2]):
            if e[1].lower() == 's' and ev[i + 1][1].lower() in ('w', 'l') and abs(ev[i + 1][2] - e[3]) < 0.005:
                va = ev[i + 1][3] + 0.04; vb = ev[i + 2][2]               # the vowel: events hold consonants only
                r = measure(x, sr, e[2], e[3], ev[i + 1][3], va, vb)
                if not r: continue
                p = M.predict_proba(np.array([[r[f] for f in FEATS]]))[0, 1]
                res['%s_%.2f' % (name, e[2])] = dict(r, p_l=float(p))
                print('%s %s %.2f s+%s  P(l) %.2f | ' % (tag, name, e[2], ev[i + 1][1], p) + ' '.join('%s %.0f' % (f, r[f]) if abs(r[f]) > 20 else '%s %.2f' % (f, r[f]) for f in FEATS))
    json.dump(res, open(os.path.join(OUT, 'swsl_%s.json' % tag), 'w'), indent=0)


if __name__ == '__main__':
    if sys.argv[1] == 'men': men(sys.argv[2] if len(sys.argv) > 2 else 'spoken')
    else: ours(sys.argv[2], *(sys.argv[3:]))
