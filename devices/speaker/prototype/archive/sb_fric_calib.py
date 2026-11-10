"""Stage B TEMPORARY turbulence source: calibrate its one constant (singer.TURB_K, p_s = K U^3 A^-2.5) and check it.
Measure (Wilde 1995, ICPhS 13 vol. 4 p. 120): normalised amplitude = strongest spectral peak above 2 kHz in the
fricative (window centred 20 ms before vowel onset) minus the F1 amplitude of the vowel (20 ms after onset).
Published, voiceless, 4 speakers: strident /s, S/ -23 +- 5.6 dB, non-strident /f, T/ -41 +- 4.7 dB.
Our 1D tract is valid below ~5 kHz (stage C): the peak search is limited to 2-5 kHz, so the calibration uses /S/
(peak 2.5-4.5 kHz, textbook range: indicative) and /f/, /T/ are the independent check (no further tuning).
Slice 1: calibrated on the shipping articulation (shipping.py; teeth from the geometry).
Usage (from prototype/): python3 sb_fric_calib.py [K]   -> ../renders/sb_fric_calib.json, sb_fric_calib.mp3"""
import sys, os, json, subprocess; sys.path.insert(0, '.')
import numpy as np
import singer as S, shipping as SH, lyrics as LY

TEXT = 'ah sha[SH AA1] ah fa[F AA1] ah tha[TH AA1] ah'
NOTES = [(50, 0.5)] * 7


def spec_db(y, t, win=0.02, fs=44100):
    n = int(win * fs); i0 = int(t * fs) - n // 2
    seg = y[max(0, i0):max(0, i0) + n] * np.hamming(n)
    X = np.abs(np.fft.rfft(seg, 4 * n)); f = np.fft.rfftfreq(4 * n, 1 / fs)
    return f, 20 * np.log10(X + 1e-12)


def measure(y, art):
    out = {}
    for k, nm, t0, t1, ph in art['events']:
        if k != 'fric':
            continue
        tv = t1                                   # vowel onset = end of the consonant hold (on the beat)
        f, Hf = spec_db(y, tv - 0.02 - 0.5 * 0.0); f2, Hv = spec_db(y, tv + 0.02)
        pk = float(np.max(Hf[(f >= 2000) & (f <= 5000)])); fpk = float(f[(f >= 2000) & (f <= 5000)][np.argmax(Hf[(f >= 2000) & (f <= 5000)])])
        a1 = float(np.max(Hv[(f2 >= 300) & (f2 <= 1000)]))
        out[ph] = dict(norm_amp=round(pk - a1, 1), peak_hz=round(fpk))
    return out


def run(K, save=True):
    S.TURB_K = K
    art = SH.build(LY.parse(TEXT, NOTES), S.CPS)      # slice 1: the shipping articulation (geometric)
    y, log = S.sing(None, P0=5.7, art=art)
    m = measure(y, art)
    print('K', K, m, flush=True)
    if save:
        S.save(y, 'sb_fric_calib.wav'); d = os.path.join(S.HERE, '..', 'renders')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, 'sb_fric_calib.wav'), '-b:a', '160k',
                        os.path.join(d, 'sb_fric_calib.mp3')], check=True)
        os.remove(os.path.join(d, 'sb_fric_calib.wav'))
        json.dump(dict(K=K, measured=m, published=dict(strident=[-23, 5.6], nonstrident=[-41, 4.7])),
                  open(os.path.join(d, 'sb_fric_calib.json'), 'w'), indent=1)
    return m, y


if __name__ == '__main__':
    run(float(sys.argv[1]) if len(sys.argv) > 1 else 1e-7)
