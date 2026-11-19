"""d29: the men's w locus equation, F2 at the w (its minimum, voiced part) against the following vowel's middle F2, all
w + vowel (any onset: word-initial w and s+w etc. separately). python3 d29_wlocus.py [spoken|sung]"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = ('iy', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'ao', 'ow', 'uh', 'uw', 'ay', 'aw', 'er')


def one(x, sr, a, b, va, vb):
    S = parselmouth.Sound(x, sr); F = S.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    P = S.to_pitch(time_step=0.002, pitch_floor=60, pitch_ceiling=500)
    tt = [u for u in np.arange(a, b + 0.01, 0.002) if (P.get_value_at_time(u) or 0) > 0]
    if len(tt) < 5: return None
    f2 = np.array([F.get_value_at_time(2, u) for u in tt]); f3 = np.array([F.get_value_at_time(3, u) for u in tt])
    f1 = np.array([F.get_value_at_time(1, u) for u in tt])
    if not np.isfinite(f2).any(): return None
    k = int(np.nanargmin(f2))
    fv = [np.nanmedian([F.get_value_at_time(q, u) for u in np.linspace(va + 0.4 * (vb - va), va + 0.6 * (vb - va), 7)]) for q in (1, 2, 3)]
    return dict(F1w=float(f1[k]), F2w=float(f2[k]), F3w=float(f3[k]), F1v=float(fv[0]), F2v=float(fv[1]), F3v=float(fv[2]))


def main(mode):
    import refs
    if os.environ.get('REFS_INDEX'): refs.INDEX = os.environ['REFS_INDEX']
    R = {}
    for tok, k in refs.find_phones(['w'], mode=mode):
        ph = tok['phones']
        if k + 1 >= len(ph) or ph[k + 1][2] not in VOW: continue
        v = ph[k + 1][2]; ctx = 'initial' if k == 0 else ('s' if ph[k - 1][2] == 's' else 'other')
        L = R.setdefault(v, [])
        if len([q for q in L if q['ctx'] == ctx]) >= 40: continue
        try:
            x, sr, t0 = refs.load(tok, pad=0.1)
            r = one(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][0] - t0, ph[k + 1][1] - t0)
        except Exception: r = None
        if r and all(np.isfinite(list(r.values()))): r['ctx'] = ctx; r['v'] = v; L.append(r)
    A = [r for L in R.values() for r in L]
    x = np.array([r['F2v'] for r in A]); y = np.array([r['F2w'] for r in A])
    k, c = np.polyfit(x, y, 1)
    print(mode, 'n', len(A), 'w locus: F2w = %.3f F2v + %.0f  (r %.2f)' % (k, c, np.corrcoef(x, y)[0, 1]))
    for v in VOW:
        L = R.get(v, [])
        if len(L) >= 5:
            print('  %-3s n %3d  w F1/F2/F3 %4.0f %4.0f %4.0f   vowel F2 %4.0f' % (v, len(L), *np.median([[q['F1w'], q['F2w'], q['F3w']] for q in L], 0), np.median([q['F2v'] for q in L])))
    for ctx in ('initial', 's', 'other'):
        q = [r for r in A if r['ctx'] == ctx]
        if len(q) > 5:
            kk, cc = np.polyfit([r['F2v'] for r in q], [r['F2w'] for r in q], 1); print('  ctx %-7s n %3d  F2w = %.3f F2v + %.0f' % (ctx, len(q), kk, cc))
    json.dump(dict(k=k, c=c, tokens=A), open(os.path.join(HERE, '..', 'research', 'runs', 'd29', 'wlocus_%s.json' % mode), 'w'), indent=0)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'spoken')
