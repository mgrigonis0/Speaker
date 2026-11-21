"""d36: w vs l — formants at the consonant's middle and the transition into the vowel, real sung men vs ours.
F1-F3 by Burg LPC (parselmouth) at 50 % of the consonant and at +30 / +60 ms into the vowel. Ours from render_ours of
short words (events give the consonant span).  python3 d36_wl.py refs M | ours"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def fmts(x, sr, t, maxf=5000):
    S = parselmouth.Sound(np.asarray(x, float), sr)
    F = S.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=maxf, window_length=0.025)
    return [F.get_value_at_time(i, t) for i in (1, 2, 3)]


def refs_run(sex):
    import refs
    for c in ('w', 'l', 'r'):
        R = []
        for tok, k in refs.find_phones([c], mode='sung', sex=sex):
            ph = tok['phones']
            if k + 1 >= len(ph) or ph[k + 1][2] not in ('ay', 'iy', 'ih', 'eh', 'ae', 'aa', 'ah', 'ow', 'uw', 'ey'): continue
            a, b = ph[k][0], ph[k][1]
            if b - a < 0.04: continue
            try: x, sr, t0 = refs.load(tok, pad=0.1)
            except Exception: continue
            m = fmts(x, sr, (a + b) / 2 - t0); v = fmts(x, sr, b + 0.06 - t0)
            if np.isfinite(m).all() and np.isfinite(v).all(): R.append(m + v)
            if len(R) >= 150: break
        R = np.array(R); print('refs %s %s n %3d  mid F1 %4.0f F2 %4.0f F3 %4.0f | vowel+60ms F2 %4.0f F3 %4.0f' % (
            sex, c, len(R), *np.median(R[:, :3], 0), *np.median(R[:, 4:6], 0)))


def ours_run():
    import line_probe as LP
    W = [('we', 'w'), ('wine', 'w'), ('white', 'w'), ('swing', 'w'), ('lie', 'l'), ('lamb', 'l'), ('leaf', 'l'), ('row', 'r'), ('rain', 'r')]
    for w, c in W:
        y, fs, art = LP.render_ours(w, [(52, 0.6)])
        ev = [(a, b) for k_, ph, a, b, p in art['events'] if ph == c and b > a]
        if not ev: print(w, 'no', c, [e[1] for e in art['events']]); continue
        a, b = ev[0]; x = np.nan_to_num(np.asarray(y, float))
        m = fmts(x, int(fs), (a + b) / 2); v = fmts(x, int(fs), b + 0.06)
        print('ours %-6s %s  mid F1 %4.0f F2 %4.0f F3 %4.0f | vowel+60ms F2 %4.0f F3 %4.0f  (dur %3.0f ms)' % (w, c, *m, v[1], v[2], (b - a) * 1000))


if __name__ == '__main__':
    refs_run(sys.argv[2]) if sys.argv[1] == 'refs' else ours_run()
