"""d37: the consonant bench — every consonant, by position (onset before a vowel / coda after one), real sung tokens
(library, men or women) vs ours (the same words sung alone at D3 / A4). Per consonant token:
  dur    labelled duration (ours: the plan's span incl. its transitions, 20 ms each side)
  voi    voiced share (5 ms ac pitch)               lvl   level re the neighbouring vowel's loudest 30 ms (dB)
  cen    spectral centroid 1-8 kHz of its loudest 30 ms (Hz; fricatives / bursts)
Ranked by a gap score: |log dur ratio| x 3 + |voi diff| x 2 + |lvl diff| / 6 + |log cen ratio| x 3.
    python3 d37_cons.py refs M|F     (caches research/runs/d37/cons_refs_SEX.json)
    python3 d37_cons.py ours M|F TAG (env = body; table to research/runs/d37/cons_TAG.md)"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd37'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
CONS = ['p', 'b', 't', 'd', 'k', 'g', 'ch', 'jh', 'f', 'v', 'th', 'dh', 's', 'z', 'sh', 'hh', 'm', 'n', 'ng', 'l', 'r', 'w', 'y']
WORDS = ('pay bay tea day key go chin gin fan van thin then sea zoo she he me no sing lay ray way yes '
         'cup cab cat bad back bag each edge leaf leave bath bathe kiss his wish him in long all car now').split()


def measure(x, sr, a, b, va, vb):
    S = parselmouth.Sound(np.asarray(x, float), sr)
    P = S.to_pitch_ac(time_step=0.005, pitch_floor=70, pitch_ceiling=800).selected_array['frequency']
    tp = np.arange(len(P)) * 0.005 + 0.02
    s = (tp >= a) & (tp <= b); voi = float((P[s] > 0).mean()) if s.any() else np.nan
    w = int(0.03 * sr); hop = int(0.005 * sr)
    def lvl(t0, t1):
        best, bi = -1e9, None
        for i in range(int(t0 * sr), max(int(t1 * sr) - w, int(t0 * sr) + 1), hop):
            seg = x[i:i + w]
            if len(seg) < w: break
            e = 10 * np.log10(np.mean(seg ** 2) + 1e-12)
            if e > best: best, bi = e, i
        return best, bi
    lc, ic = lvl(a, b); lv, _ = lvl(va, vb)
    cen = np.nan
    if ic is not None:
        seg = x[ic:ic + w] * np.hanning(w); F = np.abs(np.fft.rfft(seg, 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / sr)
        band = (f >= 1000) & (f <= 8000); cen = float((F[band] * f[band]).sum() / (F[band].sum() + 1e-20))
    return dict(dur=b - a, voi=voi, lvl=lc - lv, cen=cen)


def pos_of(ph, k):
    nxt = k + 1 < len(ph) and ph[k + 1][2] in VOW; prv = k > 0 and ph[k - 1][2] in VOW
    return 'on' if nxt and not prv else ('co' if prv and not nxt else None)


def refs_run(sex, nmax=60):
    import refs
    R = {}
    for c in CONS:
        for tok, k in refs.find_phones([c], mode='sung', sex=sex):
            ph = tok['phones']; p = pos_of(ph, k)
            if p is None: continue
            key = c + '_' + p
            if len(R.get(key, [])) >= nmax: continue
            v = ph[k + 1] if p == 'on' else ph[k - 1]
            try: x, sr, t0 = refs.load(tok, pad=0.1)
            except Exception: continue
            m = measure(np.asarray(x, float), sr, ph[k][0] - t0, ph[k][1] - t0, v[0] - t0, v[1] - t0)
            R.setdefault(key, []).append(m)
            if all(len(R.get(c + '_' + pp, [])) >= nmax for pp in ('on', 'co')): break
    S = {k: {q: float(np.nanmedian([m[q] for m in v])) for q in ('dur', 'voi', 'lvl', 'cen')} | {'n': len(v)} for k, v in R.items()}
    json.dump(S, open(os.path.join(OUT, 'cons_refs_%s.json' % sex), 'w'), indent=1)
    return S


ARPA2US = {'jh': 'jh', 'ch': 'ch', 'y': 'j', 'hh': 'h'}


def ours_run(sex, tag):
    import line_probe as LP, lyrics as LY_, cmudict
    D = cmudict.dict(); m0 = 50 if sex == 'M' else 69
    R = {}
    for w in WORDS:
        pr = [p.rstrip('012').lower() for p in D[w][0]]
        y, fs, art = LP.render_ours(w, [(m0, 0.7)] * len(LY_.default_notes(w)))
        x = np.nan_to_num(np.asarray(y, float)); sr = int(fs)
        ev = [(ph, a, b) for k_, ph, a, b, p in art['events']]
        vt = art['vowel_targets']; ends = np.cumsum([d for _, d in art['notes']])
        for k, c in enumerate(pr):
            if c in VOW: continue
            p = 'on' if (k + 1 < len(pr) and pr[k + 1] in VOW and not (k > 0 and pr[k - 1] in VOW)) else ('co' if (k > 0 and pr[k - 1] in VOW and not (k + 1 < len(pr) and pr[k + 1] in VOW)) else None)
            if p is None: continue
            cand = [(a, b) for ph, a, b in ev if ph == ARPA2US.get(c, c) or ph == c]
            if not cand: continue
            a, b = (cand[0] if p == 'on' else cand[-1]); b = max(b, a + 0.035)
            if c in ('p', 'b', 't', 'd', 'k', 'g', 'ch', 'jh'):
                # the plan's span is the closure; the labels run through the burst and aspiration to the vowel
                b = b + (0.06 if c in ('p', 't', 'k', 'ch') and p == 'on' else 0.03)   # VOT ~60 / ~15-30 ms
            va = vt[0][0] + 0.03; vb = min(va + 0.3, ends[-1])
            mm = measure(x, sr, a, b, va, vb); mm['dur'] = (b - a) + 0.04     # + the transitions the labels include
            R.setdefault(c + '_' + p, []).append(mm)
    S = {k: {q: float(np.nanmedian([m[q] for m in v])) for q in ('dur', 'voi', 'lvl', 'cen')} | {'n': len(v)} for k, v in R.items()}
    ref = json.load(open(os.path.join(OUT, 'cons_refs_%s.json' % sex)))
    rows = []
    for k, o in S.items():
        r = ref.get(k)
        if not r: continue
        g = 3 * abs(np.log(o['dur'] / r['dur'])) + 2 * abs(o['voi'] - r['voi']) + abs(o['lvl'] - r['lvl']) / 6 + \
            (3 * abs(np.log(o['cen'] / r['cen'])) if np.isfinite(o['cen']) and np.isfinite(r['cen']) else 0)
        rows.append((g, k, o, r))
    rows.sort(reverse=True)
    L = ['# consonant bench %s (%s)' % (tag, sex), '', '| cons | gap | dur ours/real ms | voiced ours/real | level ours/real dB | centroid ours/real Hz |', '|---|---|---|---|---|---|']
    for g, k, o, r in rows:
        L.append('| %s | %.2f | %.0f / %.0f | %.2f / %.2f | %+.1f / %+.1f | %.0f / %.0f |' % (k, g, o['dur'] * 1000, r['dur'] * 1000, o['voi'], r['voi'], o['lvl'], r['lvl'], o['cen'], r['cen']))
    open(os.path.join(OUT, 'cons_%s.md' % tag), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L)); print('mean gap %.2f' % np.mean([g for g, *_ in rows]))
    json.dump(S, open(os.path.join(OUT, 'cons_%s.json' % tag), 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'refs': refs_run(sys.argv[2])
    else: ours_run(sys.argv[2], sys.argv[3])
