"""d74: one measurement for VocalSet's takes and our renders (see d74_vocalset.py): {midi: [F1, F2, F3, frames]}."""
import numpy as np

STEP = 0.005; MAXF = 5000.0; NF = 5; WIN = 0.025
NEAR = 0.35; LOUD_DB = 12.0; STEADY = 0.15; MIN_FR = 8


def measure(x, sr, fmax=MAXF):
    import parselmouth
    s = parselmouth.Sound(np.asarray(x, float) / (np.max(np.abs(x)) + 1e-12), float(sr))
    p = s.to_pitch_ac(time_step=STEP, pitch_floor=70.0, pitch_ceiling=600.0)
    tp = p.xs(); f0 = p.selected_array['frequency']
    fm = s.to_formant_burg(time_step=STEP, max_number_of_formants=NF, maximum_formant=fmax, window_length=WIN)
    it = s.to_intensity(minimum_pitch=70.0, time_step=STEP)
    ti = it.xs(); iv = it.values[0]
    loud = np.convolve(iv, np.ones(10) / 10, 'same').max()
    out = {}
    with np.errstate(divide='ignore', invalid='ignore'):
        mid = 69 + 12 * np.log2(f0 / 440.0)
    dm = np.abs(np.r_[np.nan, mid[2:] - mid[:-2], np.nan])          # change over 10 ms
    rows = {}
    for k, t in enumerate(tp):
        if not f0[k] > 0 or not np.isfinite(dm[k]) or dm[k] > STEADY: continue
        r = int(round(mid[k]))
        if abs(mid[k] - r) > NEAR: continue
        if np.interp(t, ti, iv) < loud - LOUD_DB: continue
        F = [fm.get_value_at_time(j, t) for j in (1, 2, 3)]
        if not all(np.isfinite(F)): continue
        rows.setdefault(r, []).append(F)
    for r, L in rows.items():
        if len(L) >= MIN_FR:
            L = np.array(L); out[r] = [float(np.round(v, 1)) for v in np.median(L, 0)] + [len(L)]
    return out
