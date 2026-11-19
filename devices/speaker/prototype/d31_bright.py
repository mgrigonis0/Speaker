"""d31: how bright the final nasal's murmur is: its band levels re the vowel's same band (vowel middle 40-60 %, murmur
middle 30-70 %), 0.2-0.6 / 1-2 / 2-4 kHz. python3 d31_bright.py men | ours WAV V0 V1 N0 N1"""
import os, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
B = ((200, 600), (1000, 2000), (2000, 4000))
def bright(x, sr, va, vb, na, nb):
    out = []
    for lo, hi in B:
        h = sosfiltfilt(butter(4, [lo, hi], 'bandpass', fs=sr, output='sos'), x)
        L = lambda a, b: 10 * np.log10(np.mean(h[int(a * sr):int(b * sr)] ** 2) + 1e-14)
        out.append(L(na + 0.3 * (nb - na), na + 0.7 * (nb - na)) - L(va + 0.4 * (vb - va), va + 0.6 * (vb - va)))
    return np.array(out)
if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs
        for mode in ('sung', 'spoken'):
            for nas in ('m', 'n'):
                R = []
                for tok, k in refs.find_phones(['ow', nas], mode=mode):
                    ph = tok['phones']
                    if k + 2 != len(ph) or ph[k + 1][1] - ph[k + 1][0] < 0.05: continue
                    try: x, sr, t0 = refs.load(tok, pad=0.1); R.append(bright(x, sr, ph[k][0] - t0, ph[k][1] - t0, ph[k + 1][0] - t0, ph[k + 1][1] - t0))
                    except Exception: pass
                    if len(R) >= 120: break
                m = np.median(R, 0); print('%-6s ow+%s n %3d  murmur re vowel: 0.2-0.6k %+5.1f  1-2k %+5.1f  2-4k %+5.1f dB' % (mode, nas, len(R), *m))
    else:
        from scipy.io import wavfile
        sr, x = wavfile.read(sys.argv[2]); m = bright(x.astype(float), sr, *map(float, sys.argv[3:7]))
        print('%-14s murmur re vowel: 0.2-0.6k %+5.1f  1-2k %+5.1f  2-4k %+5.1f dB' % (os.path.basename(sys.argv[2])[:14], *m))
