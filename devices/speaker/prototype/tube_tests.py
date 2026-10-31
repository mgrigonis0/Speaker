"""Same tests for every version (real clips, v2 formant engine, tube step A, tube v2)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import median_filter
from scipy.signal import butter, sosfilt
import parselmouth
from parselmouth.praat import call
from tube_ab2 import harmonic_tests
SR = 44100


def clicks_hf(x, thr=12.0):
    """click = sudden broadband burst: >4 kHz energy in 1 ms vs its 30 ms median, only when audible
    (within 45 dB of the clip's loudest 1 ms)."""
    h = sosfilt(butter(4, 4000, 'high', fs=SR, output='sos'), x)
    e = np.convolve(h ** 2, np.ones(44) / 44, 'same')
    full = np.convolve(x ** 2, np.ones(44) / 44, 'same')
    r = 10 * np.log10(e / (median_filter(e, size=1323) + 1e-15) + 1e-15)
    aud = 10 * np.log10(e + 1e-15) > 10 * np.log10(full.max()) - 45
    idx = np.nonzero((r > thr) & aud)[0]
    out = []
    for i in idx:
        if not out or i - out[-1][0] > 441:
            out.append((i, round(float(r[i]), 1)))
    return [(round(i / SR, 3), v) for i, v in out]


def praat_all(x, lo, hi):
    snd = parselmouth.Sound(x, SR)
    pp = call(snd, 'To PointProcess (periodic, cc)', lo, hi)
    j = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3) * 100
    s = call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    h = snd.to_harmonicity_cc(0.01, lo, 0.1, 1.0).values
    return round(j, 2), round(s, 2), round(float(np.mean(h[h > -100])), 1)


def load(p):
    x = np.load(p).astype(float) if p.endswith('.npy') else wavfile.read(p)[1].astype(float)
    if x.ndim > 1: x = x.mean(1)
    return x / np.max(np.abs(x))


ITEMS = [('real soprano', 'real/soprano-E4.wav', 200, 600), ('real female', 'real/singing-female.wav', 150, 900),
         ('real male', 'real/vignesh.wav', 75, 500),
         ('v2 formant baritone', 'out/dry_baritone.npy', 75, 500), ('tube A baritone', 'out/tube_baritone.npy', 75, 500),
         ('tube v2 baritone', 'out/tube2_baritone.npy', 75, 500),
         ('v2 formant woman', 'out/dry_woman.npy', 150, 900), ('tube A woman', 'out/tube_woman.npy', 150, 900),
         ('tube v2 woman', 'out/tube2_woman.npy', 150, 900)]
if __name__ == '__main__':
    res = {}
    for name, p, lo, hi in ITEMS:
        x = load(p)
        con, dip, am = harmonic_tests(x, lo, hi)
        c = clicks_hf(x)
        res[name] = dict(clicks=c, contrast=con, dip=dip, vib_am=am, jit_shim_hnr=praat_all(x, lo, hi))
        print(f'{name:22s} clicks {len(c):2d} {c[:6]}  contrast {con}  dip {dip}  vibAM {am}  jit/shim/HNR {res[name]["jit_shim_hnr"]}')
    json.dump(res, open('out/tube_tests.json', 'w'), indent=1)
