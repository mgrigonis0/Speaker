"""D6 (2026-11-18): what is the "wobble"? Measurement only. Inside every vowel >= 0.2 s (its middle 70 %):
  f0_mod   rms of the F0 contour (cents) after removing its linear trend, band 3-20 Hz (fast pitch wobble)
  f0_slow  the same, 0.5-3 Hz (slow drift)
  amp_mod  rms of the 10 ms level contour (dB), detrended, band 3-20 Hz (loudness wobble)
  f1_mod / f2_mod   rms of the F1 / F2 tracks (Hz, Burg), detrended, band 3-20 Hz (formant wobble)
  hnr      harmonics-to-noise (dB, Praat cc)
  jitter   local jitter (%), shimmer local (%) (Praat point process)
Men: the bench's man cuts (hb_*_man.wav, his labels); ours: the bench renders of a tag (his labels, our sound);
CHIMERA: runs/cx1's bench renders (its own segments).
    python3 wobble_probe.py TAG
"""
import os, sys, json
import numpy as np, parselmouth
from parselmouth.praat import call
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE


def band(x, fs, lo, hi):
    if len(x) < 12: return np.nan
    x = np.asarray(x, float); t = np.arange(len(x)); x = x - np.polyval(np.polyfit(t, x, 1), t)
    try:
        y = sosfiltfilt(butter(2, [lo, min(hi, 0.45 * fs)], 'band', fs=fs, output='sos'), x)
    except ValueError:
        return np.nan
    return float(np.sqrt(np.mean(y ** 2)))


def measure(path, seg):
    s = parselmouth.Sound(path); dt = 0.005; fs = 1 / dt
    P = s.to_pitch(time_step=dt, pitch_floor=60, pitch_ceiling=600)
    F = s.to_formant_burg(time_step=dt, max_number_of_formants=5, maximum_formant=5000)
    I = s.to_intensity(time_step=dt, minimum_pitch=80)
    H = s.to_harmonicity_cc(time_step=0.01, minimum_pitch=60)
    out = []
    for a, b, p in seg:
        if p not in HB.VOWELS or b - a < 0.2: continue
        a2, b2 = a + 0.15 * (b - a), b - 0.15 * (b - a); ts = np.arange(a2, b2, dt)
        f0 = np.array([P.get_value_at_time(t) for t in ts], float)
        if np.isnan(f0).mean() > 0.2: continue
        f0 = np.interp(ts, ts[~np.isnan(f0)], f0[~np.isnan(f0)]); c = 1200 * np.log2(f0 / np.median(f0))
        f1 = np.array([F.get_value_at_time(1, t) for t in ts], float); f2 = np.array([F.get_value_at_time(2, t) for t in ts], float)
        f1 = np.interp(ts, ts[~np.isnan(f1)], f1[~np.isnan(f1)]) if (~np.isnan(f1)).sum() > 3 else f1
        f2 = np.interp(ts, ts[~np.isnan(f2)], f2[~np.isnan(f2)]) if (~np.isnan(f2)).sum() > 3 else f2
        lv = np.array([I.get_value(t) for t in ts], float)
        part = s.extract_part(a2, b2)
        pp = call(part, 'To PointProcess (periodic, cc)', 60, 600)
        try:
            jit = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3) * 100
            shi = call([part, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
        except Exception:
            jit = shi = np.nan
        hn = np.array([H.get_value(t) for t in np.arange(a2, b2, 0.01)], float); hn = hn[np.isfinite(hn) & (hn > -100)]
        out.append(dict(v=p, dur=b - a, f0_mod=band(c, fs, 3, 20), f0_slow=band(c, fs, 0.5, 3), amp_mod=band(lv, fs, 3, 20),
                        f1_mod=band(f1, fs, 3, 20), f2_mod=band(f2, fs, 3, 20), hnr=float(np.median(hn)) if len(hn) else np.nan,
                        jitter=jit, shimmer=shi))
    return out


def collect(kind, tag=None):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx))
            import cx_probe as CX
            S = json.load(open(fn + '.seg.json'))['segments']; seg = [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]
            R += measure(fn + '.wav', seg); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag))
        J = json.load(open(fn + '.json')); seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        R += measure((os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)) if kind == 'man' else fn + '.wav'), seg)
    return R


def show(name, R):
    keys = ('f0_mod', 'f0_slow', 'amp_mod', 'f1_mod', 'f2_mod', 'hnr', 'jitter', 'shimmer')
    med = {k: float(np.nanmedian([r[k] for r in R])) for k in keys}
    print('%-10s n %2d  ' % (name, len(R)) + '  '.join('%s %.2f' % (k, med[k]) for k in keys))
    return med


if __name__ == '__main__':
    tag = sys.argv[1]
    res = dict(men=show('men', collect('man', tag)), ours=show('ours', collect('ours', tag)), chimera=show('chimera', collect('chimera')))
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd6'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd6', 'wobble_%s.json' % tag), 'w'), indent=1)
