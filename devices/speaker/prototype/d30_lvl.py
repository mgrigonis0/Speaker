"""d30: level contour (0.1-5 kHz, 10 ms) through s -> w -> front vowel, re the vowel's middle, on a time axis from the
w's start (label / event). Men: library sw + iy/ih words (spoken / sung). Ours: renders. python3 d30_lvl.py men | ours FILE T_W T_V0 T_V1"""
import os, sys, json
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TT = np.arange(-0.06, 0.141, 0.01)


def contour(x, sr, tw, va, vb):
    xl = sosfiltfilt(butter(4, [100, min(5000, sr / 2 - 100)], 'bandpass', fs=sr, output='sos'), x)
    L = lambda a, b: 10 * np.log10(np.mean(xl[max(int(a * sr), 0):int(b * sr)] ** 2) + 1e-14)
    ref = L(va + 0.4 * (vb - va), va + 0.6 * (vb - va))
    return np.array([L(tw + t - 0.005, tw + t + 0.005) - ref for t in TT])


if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs
        for mode in ('spoken', 'sung'):
            C = []
            for tok, k in refs.find_phones(['s', 'w'], mode=mode):
                ph = tok['phones']
                if k + 2 >= len(ph) or ph[k + 2][2] not in ('iy', 'ih'): continue
                try: x, sr, t0 = refs.load(tok, pad=0.15)
                except Exception: continue
                C.append(contour(x, sr, ph[k + 1][0] - t0, ph[k + 2][0] - t0, ph[k + 2][1] - t0))
                if len(C) >= 120: break
            print(mode, 'n', len(C), 'w-start rel ms:', ' '.join('%d' % (t * 1000) for t in TT[::2]))
            print('   median dB re vowel     ', ' '.join('%5.1f' % v for v in np.median(C, 0)[::2]))
    else:
        from scipy.io import wavfile
        sr, x = wavfile.read(sys.argv[2]); x = x.astype(float)
        c = contour(x, sr, *map(float, sys.argv[3:6]))
        print(os.path.basename(sys.argv[2]), ' '.join('%5.1f' % v for v in c[::2]))
