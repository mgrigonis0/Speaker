"""d34: prevocalic r after a stop (gr br pr tr kr dr): F1-F3 at the r's middle (Burg) and its level re the following
vowel's middle (100-5000 Hz), plus the r's duration. Men: sung NUS/GTS tokens (refs). Ours: words rendered at D3.
python3 d34_r.py men | ours [TAG]"""
import os, sys
import numpy as np, parselmouth
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
V = ('iy', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'ao', 'ow', 'uh', 'uw', 'ay', 'aw', 'er', 'oy')
def meas(x, sr, a, b, va, vb):
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    m = 0.5 * (a + b); f = [np.nanmedian([F.get_value_at_time(q, t) for t in np.linspace(m - 0.01, m + 0.01, 5)]) for q in (1, 2, 3)]
    h = sosfiltfilt(butter(4, [100, 5000], 'bandpass', fs=sr, output='sos'), x)
    L = lambda p, q: 10 * np.log10(np.mean(h[int(p * sr):max(int(q * sr), int(p * sr) + 1)] ** 2) + 1e-20)
    return f + [L(m - 0.01, m + 0.01) - L(va + 0.4 * (vb - va), va + 0.6 * (vb - va)), (b - a) * 1000]
if sys.argv[1] == 'men':
    import refs
    R = []
    for tok, k in refs.find_phones(['r'], mode='sung'):
        ph = tok['phones']
        if k == 0 or k + 1 >= len(ph) or ph[k - 1][2] not in ('g', 'b', 'p', 't', 'k', 'd') or ph[k + 1][2] not in V: continue
        try: x, sr, t0 = refs.load(tok, pad=0.1); R.append(meas(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][0] - t0, ph[k + 1][1] - t0))
        except Exception: pass
        if len(R) >= 150: break
    R = np.array(R); print('men sung C+r n %d: F1 %.0f F2 %.0f F3 %.0f level %.1f dB re vowel, dur %.0f ms' % ((len(R),) + tuple(np.nanmedian(R, 0))))
else:
    import line_probe as LP
    R = []
    for w in ('grace', 'grain', 'bright', 'brown', 'tree', 'cry', 'pray', 'drum'):
        y, fs, art = LP.render_ours(w, [(50, 0.8)]); x = np.nan_to_num(np.asarray(y, float)); ev = art['events']
        for i, e in enumerate(ev):
            if e[1].lower() == 'r' and i + 1 < len(ev):
                va = e[3]; vb = ev[i + 1][2] if ev[i + 1][2] > va + 0.1 else va + 0.3
                r = meas(x, int(fs), e[2], e[3], va, vb); R.append(r); print(' ', w, np.round(r, 1))
    R = np.array(R); print('ours %s C+r n %d: F1 %.0f F2 %.0f F3 %.0f level %.1f dB re vowel, dur %.0f ms' % ((sys.argv[2] if len(sys.argv) > 2 else '', len(R)) + tuple(np.nanmedian(R, 0))))
