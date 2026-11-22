"""d37: stop bursts — the peak of the 2-8 kHz band (5 ms frames) at a stop's release, re the following vowel's 2-8 kHz
level (its loudest 30 ms), word-initial stops before a vowel. Reals: the release = the frame of steepest 2-8 kHz rise
inside the stop's label (+-; the label ends at the vowel); ours: the plan's release time. Also the 20-60 ms after
(aspiration / transition) in the same band.  python3 d37_burst.py refs M|F ; python3 d37_burst.py ours M|F"""
import os, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
STOPS = tuple(os.environ.get('STOPS', 'p,t,k,b,d,g').split(','))


def band_db(x, sr):
    sos = butter(4, [2000, min(8000, 0.45 * sr)], 'band', fs=sr, output='sos'); y = sosfiltfilt(sos, x)
    h = int(0.005 * sr)
    return np.array([10 * np.log10(np.mean(y[i:i + h] ** 2) + 1e-14) for i in range(0, len(y) - h, h)])


def burst(e, i_rel, iv0, iv1):
    v = e[iv0:iv1]; vm = np.max(np.convolve(v, np.ones(6) / 6, 'valid')) if len(v) > 6 else np.nan
    pk = np.max(e[max(i_rel - 2, 0):i_rel + 4]); asp = np.mean(e[i_rel + 4:i_rel + 12])
    return pk - vm, asp - vm


def refs_run(sex):
    import refs
    for c in STOPS:
        R = []
        for tok, k in refs.find_phones([c], mode='sung', sex=sex):
            ph = tok['phones']
            if not (k + 1 < len(ph) and ph[k + 1][2] in VOW): continue
            a, b = ph[k][0], ph[k][1]; va, vb = ph[k + 1][0], ph[k + 1][1]
            if b - a < 0.03 or vb - va < 0.1: continue
            try: x, sr, t0 = refs.load(tok, pad=0.05)
            except Exception: continue
            e = band_db(np.asarray(x, float), sr); h = 0.005
            ia, ib = int((a - t0) / h), int((b - t0) / h)
            if ib - ia < 4: continue
            i_rel = ia + int(np.argmax(np.diff(e[ia:ib + 1])))
            R.append(burst(e, i_rel, int((va - t0) / h), int((vb - t0) / h)))
            if len(R) >= 120: break
        R = np.array(R); print('refs %s %s n %3d  burst %+5.1f dB  (IQR %+.0f..%+.0f)  then %+5.1f dB  re the vowel, 2-8 kHz' % (
            sex, c, len(R), np.median(R[:, 0]), *np.percentile(R[:, 0], [25, 75]), np.median(R[:, 1])))


def ours_run(sex):
    import line_probe as LP
    m0 = 50 if sex == 'M' else 69
    W = dict(p=['pay', 'pie', 'pool'], t=['tea', 'tie', 'two'], k=['key', 'car', 'cool'], b=['bay', 'buy', 'boo'],
             d=['day', 'die', 'do'], g=['go', 'guy', 'gay'])
    for c in STOPS:
        R = []
        for w in W[c]:
            y, fs, art = LP.render_ours(w, [(m0, 0.7)]); x = np.nan_to_num(np.asarray(y, float)); sr = int(fs)
            e = band_db(x, sr); h = 0.005
            t_rel = [t for t, ph in art['releases'] if ph == c][0]
            va = art['vowel_targets'][0][0]
            R.append(burst(e, int(t_rel / h), int((t_rel + 0.08) / h), int((t_rel + 0.35) / h)))
        R = np.array(R); print('ours %s %s burst %+5.1f dB  then %+5.1f dB  (%s)' % (sex, c, np.median(R[:, 0]), np.median(R[:, 1]), ' '.join('%+.0f' % v for v in R[:, 0])))


if __name__ == '__main__':
    refs_run(sys.argv[2]) if sys.argv[1] == 'refs' else ours_run(sys.argv[2])
