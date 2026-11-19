"""d28: the w after s ("sweet" heard as "sleet"). Ours: the sells line and an s-w check line, rendered with the body's
defaults plus extra switches; at each w the deepest point (F2 minimum, w +-20 ms) F1-F3, level re the vowel, and F2 / F3
every 10 ms from the w's start to 80 ms into the vowel. Men: library tokens of sw- words (python3 d28_sw.py men).
python3 d28_sw.py TAG   (switches from the environment)  ->  renders/d28/{sells,sw}_TAG.wav, research/runs/d28/sw_TAG.json"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from d26_glide import meas
LINES = {'sw': ('sweet swans swim in sweet wine', [(50, .6), (52, .6), (53, .6), (52, .35), (50, .6), (48, 1.0)])}


def track(x, sr, a, n=10, step=0.01):
    s = parselmouth.Sound(x, sr); F = s.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    return [[round(F.get_value_at_time(k, a + i * step) or float('nan')) for k in (2, 3)] for i in range(n)]


def vonset(x, sr, a, b):
    """first voiced moment (Praat pitch, 2 ms) after a (the w's labelled start) - 40 ms, searched to b + 60 ms; and the
    end of the s's noise (4-8 kHz level falls 20 dB below its peak in the s), both in ms re the w's labelled start"""
    s = parselmouth.Sound(x, sr); P = s.to_pitch(time_step=0.002, pitch_floor=60, pitch_ceiling=500)
    t = np.arange(a - 0.04, b + 0.06, 0.002); v = [P.get_value_at_time(u) for u in t]
    on = next((u for u, f in zip(t, v) if f == f and f > 0), float('nan'))
    from scipy.signal import butter, sosfiltfilt
    hp = sosfiltfilt(butter(4, [4000, min(7900, sr / 2 - 100)], 'bandpass', fs=sr, output='sos'), x)
    t2 = np.arange(max(a - 0.08, 0.005), b + 0.03, 0.002); h = int(0.0025 * sr)
    L = np.array([10 * np.log10(np.mean(hp[max(int(u * sr) - h, 0):int(u * sr) + h] ** 2) + 1e-12) for u in t2])
    pk = int(np.argmax(L)); off = next((t2[k] for k in range(pk, len(t2)) if L[k] < L[pk] - 20), float('nan'))
    ms = lambda u: round((u - a) * 1000) if u == u else float("nan")
    return ms(on), ms(off)


def voiced_w(x, sr, a, b, va, vb):
    """ms of voiced w: from voice onset to the moment F2 has risen half-way from the w's minimum to the vowel's middle"""
    on = vonset(x, sr, a, b)[0]
    if on != on: return float('nan')
    S = parselmouth.Sound(x, sr); F = S.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    t0 = a + on / 1000; t = np.arange(t0, vb, 0.002); f2 = np.array([F.get_value_at_time(2, u) for u in t])
    fv = F.get_value_at_time(2, 0.5 * (va + vb)); k = int(np.nanargmin(np.where(t <= b + 0.03, f2, np.nan)))
    mid = 0.5 * (f2[k] + fv); up = [j for j in range(k, len(t)) if f2[j] > mid]
    return round((t[up[0]] - t0) * 1000) if up else float('nan')


def men():
    import refs
    out = []
    for w in ('sweet', 'swim', 'swing', 'sweat', 'swear', 'sway', 'swift', 'swallow', 'sweep', 'swell'):
        for mode in ('spoken', 'sung'):
            for tok in refs.find(w, mode=mode)[:12]:
                ph = tok['phones']
                if len(ph) < 3 or ph[0][2] != 's' or ph[1][2] != 'w': continue
                try: x, sr, t0 = refs.load(tok)
                except Exception: continue
                a, b = ph[1][0] - t0, ph[1][1] - t0; va, vb = ph[2][0] - t0, ph[2][1] - t0
                m = meas(x, sr, a, b, va, vb, 'w')
                if m: out.append(dict(word=w, mode=mode, w=[round(v) for v in m[:3]], vowel=[round(v) for v in m[3:6]],
                                      level=round(m[6], 1), dur_ms=round((b - a) * 1000), s_ms=round((ph[0][1] - ph[0][0]) * 1000),
                                      track=track(x, sr, a), von_noise=vonset(x, sr, a, b), vw=voiced_w(x, sr, a, b, va, vb)))
    for mode in ('spoken', 'sung'):
        R = [r for r in out if r['mode'] == mode]
        if R:
            print(mode, 'n', len(R), 'w F1-3', np.nanmedian([r['w'] for r in R], 0), 'level', np.nanmedian([r['level'] for r in R]),
                  'w ms', np.median([r['dur_ms'] for r in R]), 's ms', np.median([r['s_ms'] for r in R]),
                  'voice onset / s noise end re w start (ms)', np.nanmedian([r['von_noise'] for r in R], 0), np.nanpercentile([r['von_noise'][0] for r in R], [25, 75]),
                  'voiced w ms', np.nanmedian([r['vw'] for r in R]), np.nanpercentile([r['vw'] for r in R], [25, 75]))
            print('   F2/F3 every 10 ms from w start', np.round(np.nanmedian([r['track'] for r in R], 0)).astype(int).tolist())
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'sw_men.json'), 'w'), indent=0)


def ours(tag):
    import line_probe as LP, lines as LN
    from scipy.io import wavfile
    res = {}
    for name, (T, N) in (('sells', LN.LINES['sells']), ('sw', LINES['sw'])):
        y, fs, art = LP.render_ours(T, N); x = np.asarray(y, float)
        wavfile.write(os.path.join(HERE, '..', 'renders', 'd28', '%s_%s.wav' % (name, tag)), int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
        ev = art['events']
        for i, e in enumerate(ev):
            k, p, a, b = e[:4]
            if p != 'w': continue
            after_s = i > 0 and ev[i - 1][1] == 's' and abs(ev[i - 1][3] - a) < 0.005
            m = meas(x, int(fs), a - 0.03, b + 0.03, b + 0.08, b + 0.16, 'w')
            tr = track(x, int(fs), a)
            vn = vonset(x, int(fs), a, b); vw = voiced_w(x, int(fs), a, b, b + 0.08, b + 0.16)
            res['%s_%.2f' % (name, a)] = dict(after_s=after_s, w=[round(v) for v in m[:3]], level=round(m[6], 1), track=tr, w_ms=round((b - a) * 1000), von_noise=vn, vw=vw)
            print('%s %s w%s at %.2f (%d ms): F %s level %.1f | voice on / s noise end %s ms, voiced w %s ms' % (tag, name, ' (after s)' if after_s else '', a, (b - a) * 1000, np.round(m[:3]).astype(int), m[6], vn, vw))
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'sw_%s.json' % tag), 'w'), indent=0)


if __name__ == '__main__':
    for d in ('research/runs/d28', 'renders/d28'): os.makedirs(os.path.join(HERE, '..', d), exist_ok=True)
    men() if sys.argv[1] == 'men' else ours(sys.argv[1])
