"""d37: the l — formants F1-F3 and level (re the word's loudest vowel) at the l's middle, word-initial (onset) and
word-final / pre-consonant (coda), real sung tokens vs ours.  python3 d37_l.py refs M|F ; python3 d37_l.py ours"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}


def meas(x, sr, a, b, va):
    S = parselmouth.Sound(np.asarray(x, float), sr)
    F = S.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000 if SEX == 'M' else 5500, window_length=0.025)
    I = S.to_intensity(minimum_pitch=75, time_step=0.005)
    t = (a + b) / 2
    f = [F.get_value_at_time(i, t) for i in (1, 2, 3)]
    lv = I.get_value(t); vm = max((I.get_value(u) or -1e9) for u in np.linspace(va[0], va[1], 7))
    return f + [lv - vm]


def refs_run():
    import refs
    on, co = [], []
    for tok, k in refs.find_phones(['l'], mode='sung', sex=SEX):
        ph = tok['phones']; a, b = ph[k][0], ph[k][1]
        if b - a < 0.04: continue
        nb = [i for i in (k - 1, k + 1) if 0 <= i < len(ph) and ph[i][2] in VOW]
        if not nb: continue
        kind = 'on' if (k + 1 < len(ph) and ph[k + 1][2] in VOW and not (k > 0 and ph[k - 1][2] in VOW)) else ('co' if (k > 0 and ph[k - 1][2] in VOW and not (k + 1 < len(ph) and ph[k + 1][2] in VOW)) else None)
        if kind is None: continue
        try: x, sr, t0 = refs.load(tok, pad=0.1)
        except Exception: continue
        v = ph[nb[0]]; r = meas(x, sr, a - t0, b - t0, (v[0] - t0, v[1] - t0))
        if np.isfinite(r).all(): (on if kind == 'on' else co).append(r)
        if len(on) >= 120 and len(co) >= 120: break
    for nm, R in (('onset', on), ('coda', co)):
        R = np.array(R); print('refs %s l %-5s n %3d  F1 %4.0f F2 %4.0f F3 %4.0f  level %+5.1f dB  (F2 IQR %4.0f-%4.0f)' % (SEX, nm, len(R), *np.median(R, 0), *np.percentile(R[:, 1], [25, 75])))


def ours_run():
    import line_probe as LP
    W = [('lamb', 'on'), ('little', 'on'), ('love', 'on'), ('light', 'on'), ('leaf', 'on'), ('all', 'co'), ('bell', 'co'),
         ('feel', 'co'), ('cold', 'co'), ('fleece', 'cl'), ('blue', 'cl'), ('clean', 'cl')]
    m = 50 if SEX == 'M' else 67
    for w, kind in W:
        import lyrics as LY_; nn = len(LY_.default_notes(w)); y, fs, art = LP.render_ours(w, [(m, 0.7)] * nn)
        ev = [(a, b) for k_, ph, a, b, p in art['events'] if ph == 'l']
        if not ev: print(w, 'no l'); continue
        a, b = ev[0]; b = max(b, a + 0.04)
        va = art['vowel_targets'][0][0]; vb = va + 0.25
        r = meas(np.nan_to_num(np.asarray(y, float)), int(fs), a, b, (va + 0.03, vb))
        print('ours %s %-7s %s  F1 %4.0f F2 %4.0f F3 %4.0f  level %+5.1f dB  (l %3.0f ms)' % (SEX, w, kind, *r, (b - a) * 1000))


SEX = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('SEX', 'M')
if __name__ == '__main__':
    if not sys.argv[1].startswith('locus'): refs_run() if sys.argv[1] == 'refs' else ours_run()


def f2_at(x, sr, t):
    S = parselmouth.Sound(np.asarray(x, float), sr)
    F = S.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000 if SEX == 'M' else 5500, window_length=0.025)
    return F.get_value_at_time(2, t)


def locus_refs():
    import refs
    P = []
    for tok, k in refs.find_phones(['l'], mode='sung', sex=SEX):
        ph = tok['phones']
        if not (k + 1 < len(ph) and ph[k + 1][2] in VOW) or (k > 0 and ph[k - 1][2] in VOW): continue
        a, b = ph[k][0], ph[k][1]; va, vb = ph[k + 1][0], ph[k + 1][1]
        if b - a < 0.04 or vb - va < 0.1: continue
        try: x, sr, t0 = refs.load(tok, pad=0.1)
        except Exception: continue
        fl = f2_at(x, sr, (a + b) / 2 - t0); fv = f2_at(x, sr, (va + vb) / 2 - t0)
        if np.isfinite(fl) and np.isfinite(fv): P.append((fv, fl, ph[k + 1][2]))
        if len(P) >= 400: break
    P_ = np.array([(a, b) for a, b, c in P]); k, c = np.polyfit(P_[:, 0], P_[:, 1], 1)
    print('refs %s l-onset locus: F2_l = %.2f F2_v + %.0f  (n %d)' % (SEX, k, c, len(P)))
    for v in ('iy', 'ih', 'eh', 'ae', 'ay', 'ah', 'aa', 'ow', 'uw'):
        q = np.array([(a, b) for a, b, cc in P if cc == v])
        if len(q) >= 5: print('   %-3s n %3d  vowel F2 %4.0f  l F2 %4.0f' % (v, len(q), np.median(q[:, 0]), np.median(q[:, 1])))


def locus_ours():
    import line_probe as LP, lyrics as LY_
    W = ['leaf', 'lid', 'let', 'lamb', 'light', 'love', 'lot', 'low', 'loose']
    m = 50 if SEX == 'M' else 67; P = []
    for w in W:
        y, fs, art = LP.render_ours(w, [(m, 0.7)] * len(LY_.default_notes(w)))
        ev = [(a, b) for k_, ph, a, b, p in art['events'] if ph == 'l']; a, b = ev[0]; b = max(b, a + 0.04)
        va = art['vowel_targets'][0][0]; x = np.nan_to_num(np.asarray(y, float))
        fl = f2_at(x, int(fs), (a + b) / 2); fv = f2_at(x, int(fs), va + 0.15); P.append((fv, fl))
        print('   %-6s vowel F2 %4.0f  l F2 %4.0f' % (w, fv, fl))
    P = np.array(P); k, c = np.polyfit(P[:, 0], P[:, 1], 1)
    print('ours %s l-onset locus: F2_l = %.2f F2_v + %.0f' % (SEX, k, c))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1].startswith('locus'):
    locus_refs() if sys.argv[1] == 'locus_refs' else locus_ours()
