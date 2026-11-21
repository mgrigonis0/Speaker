"""d35: voice-source colour of sung /a/-like vowels, ours vs the library singers at the same pitch: H1-H2 (dB, the
first two harmonics' amplitudes from the spectrum), H1-A1 (A1 = the strongest harmonic 500-1100 Hz), A1-A3 (A3 = the
strongest 2000-3200 Hz: the high-frequency tilt), HNR. python3 d35_source.py refs M|F | ours [midis] (env = body)"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def feats(x, sr, f0):
    n = len(x); X = np.abs(np.fft.rfft(x * np.hanning(n), 8 * n)); f = np.fft.rfftfreq(8 * n, 1 / sr)
    def h(fr):
        s = (f > fr * 0.9) & (f < fr * 1.1); return 20 * np.log10(X[s].max() + 1e-12)
    def band(a, b):
        s = (f > a) & (f < b); return 20 * np.log10(X[s].max() + 1e-12)
    S = parselmouth.Sound(x, sr); hnr = parselmouth.praat.call(S.to_harmonicity_cc(minimum_pitch=max(60, f0 / 2)), 'Get mean', 0, 0)
    return [h(f0) - h(2 * f0), h(f0) - band(500, 1100), band(500, 1100) - band(2000, 3200), hnr]


if sys.argv[1] == 'refs':
    import refs
    sex = sys.argv[2]; R = {}
    for v in ('aa', 'ah', 'ao'):
        for tok, k in refs.find_phones([v], mode='sung', sex=sex):
            ph = tok['phones']; a, b = ph[k][0], ph[k][1]
            if b - a < 0.25: continue
            try: x, sr, t0 = refs.load(tok, pad=0.0)
            except Exception: continue
            m = 0.5 * (a + b) - t0; seg = x[int((m - 0.08) * sr):int((m + 0.08) * sr)]
            P = parselmouth.Sound(seg, sr).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=900).selected_array['frequency']
            if (P > 0).sum() < 5: continue
            f0 = float(np.median(P[P > 0])); band = int(round((69 + 12 * np.log2(f0 / 440)) / 3) * 3)
            R.setdefault(band, []).append(feats(seg, sr, f0))
            if sum(len(v_) for v_ in R.values()) > 300: break
    for bd in sorted(R):
        if len(R[bd]) >= 5: print('%s midi~%d n %3d  H1-H2 %+5.1f  H1-A1 %+5.1f  A1-A3 %5.1f  HNR %4.1f' % ((sex, bd, len(R[bd])) + tuple(np.median(R[bd], 0))))
else:
    import line_probe as LP
    for p in [int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '45,50,55,60,64').split(',')]:
        y, fs, art = LP.render_ours('ma', [(p, 1.0)]); x = np.nan_to_num(np.asarray(y, float)); sr = int(fs)
        seg = x[int(0.55 * sr):int(0.71 * sr)]; f0t = 440 * 2 ** ((p - 69) / 12)
        P = parselmouth.Sound(seg, sr).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=900).selected_array['frequency']
        f0 = float(np.median(P[P > 0])) if (P > 0).any() else f0t
        print('ours %s midi %d  H1-H2 %+5.1f  H1-A1 %+5.1f  A1-A3 %5.1f  HNR %4.1f' % ((os.environ.get('TAG', ''), p) + tuple(feats(seg, sr, f0))), flush=True)
