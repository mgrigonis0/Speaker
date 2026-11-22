"""d37: sung vowel formants, real women / men vs ours. Library sung vowels (pitch <= 330 Hz women, <= 220 men, so F1 / F2
can be read), F1 F2 at the middle (Burg); ours: words sung at A3-D4 (women) / A2-D3 (men).
    python3 d37_vow.py refs F|M ; python3 d37_vow.py ours F|M"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VS = dict(iy='see', ih='sit', eh='bed', ae='cat', aa='father', ah='love', ao='law', uw='who', uh='book', ow='go', er='bird')


def fmid(x, sr, a, b, sex):
    m = 0.35 * (b - a); s = np.asarray(x, float)[int((a + m) * sr):int((b - m) * sr)]
    if len(s) < int(0.04 * sr): return None
    S = parselmouth.Sound(s, sr)
    F = S.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500 if sex == 'F' else 5000)
    t = S.duration / 2; f = [F.get_value_at_time(i, t) for i in (1, 2)]
    P = S.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=1100).selected_array['frequency']; P = P[P > 0]
    if not np.all(np.isfinite(f)) or len(P) < 2: return None
    return f[0], f[1], float(np.median(P))


if __name__ == '__main__':
    sex = sys.argv[2]; out = os.path.join(HERE, '..', 'research', 'runs', 'd37', 'vow_refs_%s.json' % sex)
    if sys.argv[1] == 'refs':
        import refs; S = {}
        pmax = 330 if sex == 'F' else 220
        for v in VS:
            R = []
            for tok, k in refs.find_phones([v], mode='sung', sex=sex):
                a, b = tok['phones'][k][0], tok['phones'][k][1]
                if b - a < 0.15: continue
                try: x, sr, t0 = refs.load(tok, pad=0.0)
                except Exception: continue
                r = fmid(x, sr, a - t0, b - t0, sex)
                if r and r[2] <= pmax: R.append(r[:2])
                if len(R) >= 150: break
            if R: S[v] = np.median(np.array(R), 0).tolist(); print('refs %s %-3s n %3d F1 %4.0f F2 %4.0f' % (sex, v, len(R), *S[v]))
        json.dump(S, open(out, 'w'), indent=1)
    else:
        import line_probe as LP, lyrics as LY_
        S = json.load(open(out)); m = 60 if sex == 'F' else 48; E = []
        for v, w in VS.items():
            y, fs, art = LP.render_ours(w, [(m, 0.6)] * len(LY_.default_notes(w)))
            va = art['vowel_targets'][0][0]; ev = [a for k_, ph, a, b, p in art['events'] if a > va + 0.02]; vb = min(ev + [va + 0.5])
            r = fmid(np.nan_to_num(np.asarray(y, float)), int(fs), va, vb, sex)
            if r and v in S:
                e1 = 12 * np.log2(r[0] / S[v][0]); e2 = 12 * np.log2(r[1] / S[v][1]); E.append((abs(e1), abs(e2), e1, e2))
                print('ours %s %-3s F1 %4.0f (real %4.0f, %+.1f st)  F2 %4.0f (real %4.0f, %+.1f st)' % (sex, v, r[0], S[v][0], e1, r[1], S[v][1], e2))
        E = np.array(E); print('%s mean |error| F1 %.2f st, F2 %.2f st; mean signed F1 %+.2f, F2 %+.2f' % (os.environ.get('TAG', 'ours'), *E.mean(0)))
