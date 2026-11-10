"""Stage 1 (2026-11-10): the low-frequency tail of the NUS recordings, for comparing our dry renders with them.

Measured on the men's own files (research/runs/stage1/note.md): after a vowel stops for a p / t / k closure, the
100-300 Hz band does not fall to silence; it sits 24 dB below the vowel at 40 ms and 35 dB below at 130 ms, the same for
all six men (KENN SAMF ZHIY: -24.3 / -26 / -31 / -35 dB at 40 / 60 / 90 / 130 ms; JLEE JTAN VKOW: -24 / -25 / -31 / -31),
while 300-600 Hz is at -43 dB by 40 ms. A tail that is the same for six singers and lives in one band is the room (or
the recording chain), not the body. Our renders are dry, so in every voiceless consonant the per-phone distance counted
this tail as a difference of ~20 dB in the lowest mel bands.

`tail(x, sr)` adds that tail to a dry signal: its 100-300 Hz part convolved with exponentially decaying noise
(RT60 0.49 s from the measured slope 0.122 dB/ms; level set so that 40-60 ms after an abrupt stop the band is 24.3 dB
below its steady level). Used only inside the bench, on our side of a comparison (`HB_ROOM=1`); never on a render the
user hears. Two declared numbers, both measured: RT60 and the level at 40 ms.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

RT60 = 0.49          # s (slope of the 100-300 Hz band 40 -> 130 ms into the fit men's p t k holds: -0.122 dB/ms)
L40 = -24.3          # dB re the steady band level, 40-60 ms after an abrupt stop (fit men, median)
BAND = (100.0, 300.0)
_G = {}


def _ir(sr, seed=7):
    n = int(1.2 * RT60 * sr); t = np.arange(n) / sr
    return np.random.default_rng(seed).standard_normal(n) * np.exp(-6.908 * t / RT60)


def _raw(x, sr):
    lo = sosfilt(butter(4, BAND, 'band', fs=sr, output='sos'), x)
    return lo, fftconvolve(lo, _ir(sr))[:len(x)]


def gain(sr):
    """the tail's gain, set on a known case: band noise that stops abruptly"""
    if sr not in _G:
        rng = np.random.default_rng(1); x = rng.standard_normal(int(1.5 * sr)); x[int(1.0 * sr):] = 0.0
        lo, tl = _raw(x, sr)
        steady = np.mean(lo[int(0.5 * sr):int(1.0 * sr)] ** 2)
        after = np.mean(tl[int(1.04 * sr):int(1.06 * sr)] ** 2)
        _G[sr] = float(np.sqrt(steady * 10 ** (L40 / 10) / after))
    return _G[sr]


def tail(x, sr):
    lo, tl = _raw(np.asarray(x, float), sr)
    return x + gain(sr) * tl


if __name__ == '__main__':
    sr = 44100; rng = np.random.default_rng(3); x = rng.standard_normal(int(1.5 * sr)); x[sr:] = 0.0
    y = tail(x, sr); b = sosfilt(butter(4, BAND, 'band', fs=sr, output='sos'), y); e = b ** 2
    st = np.mean(e[int(0.5 * sr):sr])
    print('known case (band noise stopped at 1.0 s), 100-300 Hz re steady at 20 / 40 / 60 / 90 / 130 ms:',
          ['%.1f' % (10 * np.log10(np.mean(e[int((1 + d) * sr):int((1 + d + 0.02) * sr)]) / st)) for d in (0.02, 0.04, 0.06, 0.09, 0.13)],
          '(men: -19 / -24.3 / -26 / -31 / -35)')
