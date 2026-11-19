"""d31: the formant transition into a word-final nasal. Acoustic closure = the first 5 ms frame after which the 2-4 kHz
level stays >= 15 dB below the vowel's middle (searched from 60 % of the vowel to the nasal's end). F2 / F3 at 40, 30,
20, 10 ms before it, as change re 60 ms before (Hz). python3 d31_close.py men | ours WAV V0 N1"""
import os, sys
import numpy as np, parselmouth
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OFF = (0.06, 0.04, 0.03, 0.02, 0.01)
def close_t(x, sr, va, nb):
    h = sosfiltfilt(butter(4, [2000, 4000], 'bandpass', fs=sr, output='sos'), x)
    L = lambda t: 10 * np.log10(np.mean(h[int((t - 0.0025) * sr):int((t + 0.0025) * sr)] ** 2) + 1e-14)
    ref = L(va + 0.5 * (nb - va) * 0.6); ts = np.arange(va + 0.6 * (nb - va) * 0.8, nb, 0.005)
    for i, t in enumerate(ts):
        if all(L(u) < ref - 15 for u in ts[i:i + 6]): return t
    return None
def trans(x, sr, va, nb):
    tc = close_t(x, sr, va, nb)
    if tc is None: return None
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    g = lambda k, t: np.nanmedian([F.get_value_at_time(k, u) for u in np.arange(t - 0.004, t + 0.0041, 0.002)])
    f2 = [g(2, tc - o) for o in OFF]; f3 = [g(3, tc - o) for o in OFF]
    return tc, np.array(f2[1:]) - f2[0], np.array(f3[1:]) - f3[0], f2[0]
if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs
        for mode in ('sung', 'spoken'):
            for nas in ('m', 'n'):
                R = []
                for tok, k in refs.find_phones(['ow', nas], mode=mode):
                    ph = tok['phones']
                    if k + 2 != len(ph): continue
                    try: x, sr, t0 = refs.load(tok, pad=0.1); r = trans(x, sr, ph[k][0] - t0, ph[k + 1][1] - t0)
                    except Exception: r = None
                    if r: R.append(np.r_[r[1], r[2], r[3]])
                    if len(R) >= 100: break
                R = np.array(R); m = np.nanmedian(R, 0)
                print('%-6s ow+%s n %3d F2 at -60 %4d | dF2 -40/-30/-20/-10 ms %s | dF3 %s' % (mode, nas, len(R), m[8], ' '.join('%+4d' % v for v in m[:4]), ' '.join('%+4d' % v for v in m[4:8])))
    else:
        from scipy.io import wavfile
        sr, x = wavfile.read(sys.argv[2]); r = trans(x.astype(float), sr, float(sys.argv[3]), float(sys.argv[4]))
        print('%-14s closure %.3f F2 at -60 %4d | dF2 %s | dF3 %s' % (os.path.basename(sys.argv[2])[:14], r[0], r[3], ' '.join('%+4d' % v for v in r[1]), ' '.join('%+4d' % v for v in r[2])))
