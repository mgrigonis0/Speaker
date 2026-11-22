"""d37: does the tract shorten with pitch? Per singer and vowel (library sung, men; aa ah ae eh ih iy ow uw), the middle of
each vowel: F3, F4 (Burg, 5 formants to 5 kHz men / 5.5 women) and the pitch (semitones); within singer x vowel the
pooled slopes d ln F / d semitone (a shorter tract raises every formant: F3 / F4 are set mostly by the length). Ours:
the same vowels sung at five pitches.  python3 d37_larynx.py refs M|F ; python3 d37_larynx.py ours M|F"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VS = ('aa', 'ah', 'ae', 'eh', 'ih', 'iy', 'ow', 'uw')


def mid(x, sr, a, b, sex):
    m = 0.3 * (b - a); s = np.asarray(x, float)[int((a + m) * sr):int((b - m) * sr)]
    if len(s) < int(0.06 * sr): return None
    S = parselmouth.Sound(s, sr)
    F = S.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000 if sex == 'M' else 5500)
    P = S.to_pitch_ac(time_step=0.01, pitch_floor=70 if sex == 'M' else 120, pitch_ceiling=600 if sex == 'M' else 1100).selected_array['frequency']
    P = P[P > 0]
    if len(P) < 3: return None
    t = S.duration / 2; f3, f4 = F.get_value_at_time(3, t), F.get_value_at_time(4, t)
    if not (np.isfinite(f3) and np.isfinite(f4)): return None
    return 12 * np.log2(np.median(P) / 440.0), np.log(f3), np.log(f4)


def slopes(G):
    X, Y3, Y4 = [], [], []
    for k, r in G.items():
        if len(r) < 8: continue
        r = np.array(r)
        if np.ptp(r[:, 0]) < 3: continue
        X += list(r[:, 0] - r[:, 0].mean()); Y3 += list(r[:, 1] - r[:, 1].mean()); Y4 += list(r[:, 2] - r[:, 2].mean())
    X = np.array(X)
    return np.polyfit(X, Y3, 1)[0], np.polyfit(X, Y4, 1)[0], len(X)


if __name__ == '__main__':
    sex = sys.argv[2]
    if sys.argv[1] == 'refs':
        import refs; G = {}
        for v in VS:
            n = 0
            for tok, k in refs.find_phones([v], mode='sung', sex=sex):
                a, b = tok['phones'][k][0], tok['phones'][k][1]
                if b - a < 0.15: continue
                try: x, sr, t0 = refs.load(tok, pad=0.0)
                except Exception: continue
                r = mid(x, sr, a - t0, b - t0, sex)
                if r: G.setdefault((tok['speaker'], v), []).append(r); n += 1
                if n >= 250: break
        s3, s4, n = slopes(G)
        print('library %s: d ln F3 / st %.4f (%.1f %% per octave), F4 %.4f (%.1f %% per octave), n %d' % (sex, s3, 100 * (np.exp(12 * s3) - 1), s4, 100 * (np.exp(12 * s4) - 1), n))
    else:
        import line_probe as LP; G = {}
        W = dict(aa='father', ah='love', ae='cat', eh='bed', ih='sit', iy='see', ow='go', uw='who')
        ms = (45, 48, 51, 54, 57) if sex == 'M' else (60, 63, 66, 69, 72)
        for v, w in W.items():
            for m in ms:
                import lyrics as LY_
                y, fs, art = LP.render_ours(w, [(m, 0.6)] * len(LY_.default_notes(w)))
                va = art['vowel_targets'][0][0]; ev = [a for k_, ph, a, b, p in art['events'] if a > va + 0.02]
                vb = min(ev + [va + 0.5])
                r = mid(np.nan_to_num(np.asarray(y, float)), int(fs), va, vb, sex)
                if r: G.setdefault(v, []).append(r)
        s3, s4, n = slopes(G)
        print('ours %s: d ln F3 / st %.4f (%.1f %% per octave), F4 %.4f (%.1f %% per octave), n %d' % (sex, s3, 100 * (np.exp(12 * s3) - 1), s4, 100 * (np.exp(12 * s4) - 1), n))
