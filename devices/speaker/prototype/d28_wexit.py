"""d28: how fast F2 leaves a w: ms from the w's F2 minimum to 80 % of the way to the vowel's middle F2 (and 20 -> 80 %).
Men: library w- words (d26 list) and sw- words, spoken / sung; NUS sung sw tokens. Ours: lines from d28_sw / d26_glide.
python3 d28_wexit.py men | TAG"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def wexit(x, sr, a, b, va, vb):
    S = parselmouth.Sound(x, sr); F = S.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    t = np.arange(max(a - 0.02, 0.01), vb, 0.002); f2 = np.array([F.get_value_at_time(2, u) or np.nan for u in t])
    fv = np.nanmedian([F.get_value_at_time(2, u) for u in np.linspace(va + 0.4 * (vb - va), va + 0.6 * (vb - va), 5)])
    sel = np.where((t <= b + 0.03) & np.isfinite(f2), f2, np.inf); k = int(np.argmin(sel))
    if not np.isfinite(sel[k]) or fv - f2[k] < 300: return None
    lv = lambda q: next((t[j] for j in range(k, len(t)) if f2[j] > f2[k] + q * (fv - f2[k])), np.nan)
    return dict(min_to80=round((lv(0.8) - t[k]) * 1000), t20_80=round((lv(0.8) - lv(0.2)) * 1000), f2w=round(f2[k]), f2v=round(fv))


def men():
    import refs
    if os.environ.get('REFS_INDEX'): refs.INDEX = os.environ['REFS_INDEX']
    groups = {'w': ('walk', 'way', 'we', 'well', 'with', 'want', 'wine', 'wish', 'will', 'world'),
              'sw': ('sweet', 'swim', 'swing', 'sweat', 'swear', 'sway', 'swift', 'swallow', 'sweep', 'swell')}
    out = {}
    for g, words in groups.items():
        for mode in ('spoken', 'sung'):
            R = []
            for w in words:
                for tok in refs.find(w, mode=mode)[:12]:
                    ph = tok['phones']; i = 1 if g == 'sw' else 0
                    if len(ph) < i + 2 or ph[i][2] != 'w' or (g == 'sw' and ph[0][2] != 's'): continue
                    try: x, sr, t0 = refs.load(tok, pad=0.1)
                    except Exception: continue
                    m = wexit(x, sr, ph[i][0] - t0, ph[i][1] - t0, ph[i + 1][0] - t0, ph[i + 1][1] - t0)
                    if m: R.append(m)
            if R:
                out['%s_%s' % (g, mode)] = r = {k: float(np.nanmedian([q[k] for q in R])) for k in R[0]}
                r['n'] = len(R); r['min_to80_iqr'] = np.nanpercentile([q['min_to80'] for q in R], [25, 75]).tolist()
                print(g, mode, r, flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'wexit_men.json'), 'w'), indent=1)


def ours(tag):
    from scipy.io import wavfile
    import lines as LN, lyrics as LY, score as SC, v2, d28_sw as D, d26_glide as G
    L = {'sells': (LN.LINES['sells'], 'd28'), 'sw': (D.LINES['sw'], 'd28'), 'coat': (G.LINES['coat'], 'd26'), 'wr': (G.LINES['wr'], 'd26')}
    res = {}
    for name, ((T, N), d) in L.items():
        fn = os.path.join(HERE, '..', 'renders', d, '%s_%s.wav' % (name, tag))
        if not os.path.exists(fn): continue
        sr, x = wavfile.read(fn); x = x.astype(float)
        ev = SC.build(LY.parse(T, N), v2.CPS)['events']
        for i, e in enumerate(ev):
            if e[1] != 'w': continue
            m = wexit(x, sr, e[2], e[3], e[3] + 0.08, e[3] + 0.20)
            res['%s_%.2f' % (name, e[2])] = m
            print(tag, name, '%.2f' % e[2], 'after', ev[i - 1][1] if i and abs(ev[i - 1][3] - e[2]) < 0.005 else '-', m)
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'wexit_%s.json' % tag), 'w'), indent=1)


if __name__ == '__main__':
    men() if sys.argv[1] == 'men' else ours(sys.argv[1])
