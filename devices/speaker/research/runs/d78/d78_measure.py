"""d78: one measurement for VocalSet's singers and our renders, per held semitone: vowel formants (d74's: Praat AC pitch,
Burg 5 formants below MAXF, held frames only) plus three voice-quality measures that tell a woman's voice from a man's
(Hanson & Chuang 1999: women's H1 stronger, a steeper spectrum, more breath noise):
  H1-H2  dB, the first two harmonics (uncorrected for formants: the same on both sides)
  H1-A3  dB, the first harmonic against the strongest harmonic near F3 (the spectrum's tilt)
  CPP    dB, cepstral peak prominence (Hillenbrand 1994; lower = breathier / noisier)
Harmonics from a 4-period Hann window FFT at each held frame (every 4th). -> {midi: [F1, F2, F3, H1H2, H1A3, CPP, frames]}"""
import numpy as np

STEP = 0.005; NEAR = 0.35; LOUD_DB = 12.0; STEADY = 0.15; MIN_FR = 8


def _harm(x, sr, t, f0, F3):
    n = int(4 * sr / f0); a = int(t * sr) - n // 2
    if a < 0 or a + n > len(x): return None
    seg = x[a:a + n] * np.hanning(n); N = 1 << int(np.ceil(np.log2(8 * n)))
    S = 20 * np.log10(np.abs(np.fft.rfft(seg, N)) + 1e-12); fr = np.fft.rfftfreq(N, 1 / sr)
    pk = lambda f, w: float(S[(fr > f - w) & (fr < f + w)].max())
    h1 = pk(f0, 0.15 * f0); h2 = pk(2 * f0, 0.15 * f0)
    a3 = pk(F3, max(0.6 * f0, 120))
    return h1 - h2, h1 - a3


def measure(x, sr, maxf=5000.0):
    import parselmouth
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-12)
    s = parselmouth.Sound(x, float(sr))
    p = s.to_pitch_ac(time_step=STEP, pitch_floor=70.0, pitch_ceiling=1100.0)
    tp = p.xs(); f0 = p.selected_array['frequency']
    fm = s.to_formant_burg(time_step=STEP, max_number_of_formants=5, maximum_formant=maxf, window_length=0.025)
    it = s.to_intensity(minimum_pitch=70.0, time_step=STEP); ti = it.xs(); iv = it.values[0]
    loud = np.convolve(iv, np.ones(10) / 10, 'same').max()
    with np.errstate(divide='ignore', invalid='ignore'):
        mid = 69 + 12 * np.log2(f0 / 440.0)
    dm = np.abs(np.r_[np.nan, mid[2:] - mid[:-2], np.nan]); rows = {}
    for k, t in enumerate(tp):
        if not f0[k] > 0 or not np.isfinite(dm[k]) or dm[k] > STEADY: continue
        r = int(round(mid[k]))
        if abs(mid[k] - r) > NEAR or np.interp(t, ti, iv) < loud - LOUD_DB: continue
        F = [fm.get_value_at_time(j, t) for j in (1, 2, 3)]
        if not all(np.isfinite(F)): continue
        rows.setdefault(r, []).append((t, F, f0[k]))
    out = {}
    for r, L in rows.items():
        if len(L) < MIN_FR: continue
        F = np.median([q[1] for q in L], 0); hs = []
        for t, Fk, f in L[::4]:
            h = _harm(x, sr, t, f, Fk[2])
            if h: hs.append(h)
        t0, t1 = L[0][0], L[-1][0]
        try:
            cp = parselmouth.praat.call(s.extract_part(max(0, t0 - 0.02), t1 + 0.02), 'To PowerCepstrogram', 60.0, 0.002, 5000.0, 50.0)
            cpp = parselmouth.praat.call(cp, 'Get CPPS', 'yes', 0.02, 0.0005, 60.0, 330.0, 0.05, 'parabolic', 0.001, 0.0, 'Straight', 'Robust')
        except Exception:
            cpp = np.nan
        hh = np.median(hs, 0) if hs else [np.nan, np.nan]
        out[r] = [float(np.round(v, 2)) for v in (F[0], F[1], F[2], hh[0], hh[1], cpp)] + [len(L)]
    return out
