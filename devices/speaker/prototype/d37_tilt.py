"""d37: loudness and brightness. Alpha = energy 1-5 kHz re 50 Hz-1 kHz (dB) of a vowel's middle half; level = its rms (dB).
Reals: per singer, alpha and level centred on the singer's means, the pooled slope d alpha / d level (sung /a/-like
vowels aa ah ao ae, so the vowel's formants change the alpha little). Ours: a held "ah" at lung pressures 3-16 cmH2O
(the glottis' response to effort), the slope over the pressures.
    python3 d37_tilt.py refs M|F ; python3 d37_tilt.py ours M|F"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def alpha_level(x, sr):
    x = np.asarray(x, float); X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / sr)
    lo = X[(f >= 50) & (f < 1000)].sum(); hi = X[(f >= 1000) & (f < 5000)].sum()
    return 10 * np.log10(hi / lo + 1e-20), 10 * np.log10(np.mean(x ** 2) + 1e-20)


def refs_run(sex):
    import refs
    P = {}
    for v in ('aa', 'ah', 'ao', 'ae'):
        for tok, k in refs.find_phones([v], mode='sung', sex=sex):
            a, b = tok['phones'][k][0], tok['phones'][k][1]
            if b - a < 0.25: continue
            try: x, sr, t0 = refs.load(tok, pad=0.0)
            except Exception: continue
            m = 0.25 * (b - a); s = np.asarray(x, float)[int((a - t0 + m) * sr):int((b - t0 - m) * sr)]
            if len(s) < 2048: continue
            al, lv = alpha_level(s, sr); P.setdefault(tok['speaker'], []).append((lv, al))
            if sum(len(v_) for v_ in P.values()) >= 1500: break
    X, Y = [], []
    for spk, r in P.items():
        if len(r) < 15: continue
        r = np.array(r); X += list(r[:, 0] - r[:, 0].mean()); Y += list(r[:, 1] - r[:, 1].mean())
    X, Y = np.array(X), np.array(Y); k = np.polyfit(X, Y, 1)[0]
    print('refs %s: alpha vs level, within singers: %.2f dB / dB (n %d, %d singers; level sd %.1f dB)' % (sex, k, len(X), sum(len(r) >= 15 for r in P.values()), X.std()))


def ours_run(sex):
    import v2, lyrics as LY, score as SC
    art = SC.build(LY.parse('ah', [(50 if sex == 'M' else 69, 1.0)]), v2.CPS); A = np.asarray(art['aopen'], float)
    L = np.asarray(art['lens']); nf = len(L); N = int(nf / v2.CPS * v2.FS); f0 = 440 * 2 ** (((50 if sex == 'M' else 69) - 69) / 12)
    R = []
    for pl in (3, 4.5, 6, 8, 11, 16):
        y, ug, ag = v2.synth(A, L, np.asarray(art['vp']), np.asarray(art['addu']), np.full(nf, f0), v2.lung(N, pl), teeth=art['teeth'])
        s = np.asarray(y, float)[int(0.5 * 44100):int(0.9 * 44100)]; al, lv = alpha_level(s, 44100); R.append((lv, al))
        print('  Pl %4.1f cmH2O: level %6.1f dB  alpha %6.1f dB' % (pl, lv, al))
    R = np.array(R); k = np.polyfit(R[:, 0], R[:, 1], 1)[0]
    print('ours %s (%s): alpha vs level %.2f dB / dB; level span %.1f dB over 3-16 cmH2O' % (sex, os.environ.get('V2_GLOTTIS', 'default'), k, np.ptp(R[:, 0])))


if __name__ == '__main__':
    refs_run(sys.argv[2]) if sys.argv[1] == 'refs' else ours_run(sys.argv[2])
