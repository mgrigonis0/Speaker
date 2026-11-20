"""d33: voicing through a voiced stop's closure: the share of the closure (event hold / label) with Praat pitch, and the
voice bar's level (60-400 Hz) at the closure's middle re the following vowel's same band. Men: sung b / d / g after a
vowel or word-initial, before a vowel or r. python3 d33_vbar.py men | ours TAG"""
import os, sys
import numpy as np, parselmouth
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
V = ('iy', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'ao', 'ow', 'uh', 'uw', 'ay', 'aw', 'er', 'oy')
def meas(x, sr, a, b, va, vb):
    P = parselmouth.Sound(x, sr).to_pitch(time_step=0.002, pitch_floor=60, pitch_ceiling=500)
    t = np.arange(a + 0.002, b, 0.002); vo = np.mean([(P.get_value_at_time(u) or 0) > 0 for u in t]) if len(t) else np.nan
    lo = sosfiltfilt(butter(4, [60, 400], 'bandpass', fs=sr, output='sos'), x)
    L = lambda p, q: 10 * np.log10(np.mean(lo[int(p * sr):int(q * sr)] ** 2) + 1e-20)
    m = 0.5 * (a + b); return vo, L(m - 0.01, m + 0.01) - L(va + 0.4 * (vb - va), va + 0.6 * (vb - va))
if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs
        for st in ('b', 'd', 'g'):
            R = []
            for tok, k in refs.find_phones([st], mode='sung'):
                ph = tok['phones']
                if k + 1 >= len(ph) or (k > 0 and ph[k - 1][2] not in V): continue
                j = k + 1 if ph[k + 1][2] in V else (k + 2 if ph[k + 1][2] == 'r' and k + 2 < len(ph) and ph[k + 2][2] in V else None)
                if j is None: continue
                try: x, sr, t0 = refs.load(tok, pad=0.1); R.append(meas(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[j][0] - t0, ph[j][1] - t0))
                except Exception: pass
                if len(R) >= 150: break
            R = np.array(R); print('men sung %s n %d: voiced share of the closure %.2f, voice bar %.1f dB re vowel' % (st, len(R), np.nanmedian(R[:, 0]), np.nanmedian(R[:, 1])))
    else:
        import asr_suite as A, lyrics as LY, score as SC, v2
        from scipy.io import wavfile
        tag = sys.argv[2]
        for n in A.SUITE:
            fn = os.path.join(HERE, '..', 'renders', 'asr', tag, n + '.wav')
            if not os.path.exists(fn): continue
            sr, x = wavfile.read(fn); x = x.astype(float); ev = SC.build(LY.parse(*A.SUITE[n]), v2.CPS)['events']
            for i, e in enumerate(ev):
                if e[1].lower() in ('b', 'd', 'g') and e[0] == 'stop' and i + 1 < len(ev):
                    nx = ev[i + 1]; va = (nx[3] if nx[1].lower() == 'r' else e[3]) + 0.04; vb = va + 0.12
                    vo, lv = meas(x, sr, e[2], e[3], va, vb); print('%s %s %s@%.2f hold %d ms: voiced %.2f, bar %.1f dB' % (tag, n, e[1], e[2], (e[3] - e[2]) * 1000, vo, lv))
