"""d33: stop release bursts. The release = the 2 ms frame of the steepest rise of the 2-8 kHz level inside the stop (label
or event hold +-30 ms); burst level = 2-8 kHz in the 15 ms after it re the vowel's middle (same band); burst centroid
(1-8 kHz). Men: sung p t k b d g before a vowel. python3 d33_burst.py men | ours TAG (env = the render's switches)"""
import os, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
V = ('iy', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'ao', 'ow', 'uh', 'uw', 'ay', 'aw', 'er', 'oy')
def meas(x, sr, a, b, va, vb):
    h = sosfiltfilt(butter(4, [2000, min(8000, sr / 2 - 200)], 'bandpass', fs=sr, output='sos'), x)
    L = lambda p, q: 10 * np.log10(np.mean(h[max(int(p * sr), 0):int(q * sr)] ** 2) + 1e-20)
    ts = np.arange(a, b + 0.03, 0.002); lv = np.array([L(t - 0.002, t + 0.002) for t in ts])
    if len(lv) < 4: return None
    k = int(np.argmax(np.diff(lv))) + 1; tr = ts[k]
    seg = x[int(tr * sr):int((tr + 0.015) * sr)]
    if len(seg) < 64: return None
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 2048)) ** 2; f = np.fft.rfftfreq(2048, 1 / sr); m = (f >= 1000) & (f <= 8000)
    return L(tr, tr + 0.015) - L(va + 0.4 * (vb - va), va + 0.6 * (vb - va)), float((S[m] * f[m]).sum() / S[m].sum())
if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs
        for st in ('p', 't', 'k', 'b', 'd', 'g'):
            R = []
            for tok, k in refs.find_phones([st], mode='sung'):
                ph = tok['phones']
                if k + 1 >= len(ph) or ph[k + 1][2] not in V or (k > 0 and ph[k - 1][2] not in V): continue
                try: x, sr, t0 = refs.load(tok, pad=0.1); r = meas(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][0] - t0, ph[k + 1][1] - t0)
                except Exception: r = None
                if r: R.append(r)
                if len(R) >= 120: break
            R = np.array(R); print('men sung %s n %3d: burst %+.1f dB re vowel (2-8 kHz), centroid %.0f Hz' % (st, len(R), np.median(R[:, 0]), np.median(R[:, 1])))
    else:
        import asr_suite as A, lyrics as LY, score as SC, v2
        from scipy.io import wavfile
        tag = sys.argv[2]; out = {}
        for n in A.SUITE:
            fn = os.path.join(HERE, '..', 'renders', 'asr', tag, n + '.wav')
            if not os.path.exists(fn): continue
            sr, x = wavfile.read(fn); x = x.astype(float); ev = SC.build(LY.parse(*A.SUITE[n]), v2.CPS)['events']
            for i, e in enumerate(ev):
                if e[0] == 'stop' and e[1].lower() in ('p', 't', 'k', 'b', 'd', 'g') and i + 1 < len(ev) and ev[i + 1][2] - e[3] > 0.08:
                    r = meas(x, sr, e[2], e[3], e[3] + 0.05, ev[i + 1][2])
                    if r: out.setdefault(e[1].lower(), []).append(r)
        for st in ('p', 't', 'k', 'b', 'd', 'g'):
            if st in out: R = np.array(out[st]); print('%s %s n %2d: burst %+.1f dB re vowel, centroid %.0f Hz' % (tag, st, len(R), np.median(R[:, 0]), np.median(R[:, 1])))
