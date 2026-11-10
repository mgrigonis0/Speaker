"""Singers' vowel targets (2026-11-02, after the row comparison): F1-F4 of male VocalSet singers, scales_straight on
a, e, i, o, u, and the first "row" vowel of excerpts/straight/row. Praat Burg (5 formants up to 5 kHz, 25 ms windows,
10 ms steps) on frames that are voiced with F0 <= 200 Hz (dense harmonics: formant estimates are biased towards
harmonics when F0 is high) and within 10 dB of the file's loudest frame (steady vowel, not onsets or breaths).
Per singer: the median of those frames; across singers: median and IQR. Also the band levels (LTAS re the strongest
band) of the same frames, for the spectral-level check.
Usage (from prototype/): python3 sv_vowel_targets.py   -> ../renders/sv_vowel_targets.json"""
import glob, json, os
import numpy as np
import parselmouth

BANDS = [(100, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 2500), (2500, 3000), (3000, 3500), (3500, 4000),
         (4000, 5000)]


def frames(path, fmax0=200.0):
    s = parselmouth.Sound(path)
    pt = s.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=500)
    it = s.to_intensity(time_step=0.01)
    F = s.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000, window_length=0.025)
    t = pt.xs(); f0 = pt.selected_array['frequency']
    lev = np.array([it.get_value(x) for x in t]); top = np.nanmax(lev)
    ok = (f0 > 0) & (f0 <= fmax0) & (lev > top - 10)
    return s, t[ok], F


def band_levels(s, ts, win=0.04):
    x = s.values[0]; fs = s.sampling_frequency; n = int(win * fs); P = 0
    for t in ts:
        i0 = int(t * fs) - n // 2
        if i0 < 0 or i0 + n > len(x):
            continue
        P = P + np.abs(np.fft.rfft(x[i0:i0 + n] * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / fs)
    L = np.array([10 * np.log10(np.sum(P[(f >= a) & (f < b)]) + 1e-20) for a, b in BANDS])
    return L - L.max()


def measure(path, t_range=None):
    s, ts, F = frames(path)
    if t_range is not None:
        ts = ts[(ts >= t_range[0]) & (ts <= t_range[1])]
    if len(ts) < 10:
        return None
    fm = [float(np.nanmedian([F.get_value_at_time(i, t) for t in ts])) for i in (1, 2, 3, 4)]
    return dict(F=fm, bands=band_levels(s, ts).tolist(), n=int(len(ts)))


def run():
    R = {}
    for v in 'aeiou':
        rows = {}
        for p in sorted(glob.glob(f'refs/vocalset/male*/scales/straight/*scales_straight_{v}.wav')):
            m = measure(p)
            if m:
                rows[os.path.basename(p).split('_')[0]] = m
        R[v] = rows
    rows = {}
    for p in sorted(glob.glob('refs/vocalset/male*/excerpts/straight/*row_straight.wav')):
        s = parselmouth.Sound(p); it = s.to_intensity(); tt = it.xs(); vv = it.values[0]
        on = tt[np.argmax(vv > vv.max() - 20)]
        m = measure(p, (on + 0.25, on + 0.75))
        if m:
            rows[os.path.basename(p).split('_')[0]] = m
    R['row'] = rows
    S = {}
    for v, rows in R.items():
        Fm = np.array([r['F'] for r in rows.values()]); Bm = np.array([r['bands'] for r in rows.values()])
        S[v] = dict(n_singers=len(rows), F_median=np.round(np.median(Fm, 0)).tolist(),
                    F_q25=np.round(np.percentile(Fm, 25, 0)).tolist(), F_q75=np.round(np.percentile(Fm, 75, 0)).tolist(),
                    bands_median=np.round(np.median(Bm, 0), 1).tolist(), bands_q25=np.round(np.percentile(Bm, 25, 0), 1).tolist(),
                    bands_q75=np.round(np.percentile(Bm, 75, 0), 1).tolist())
        print(v, S[v]['n_singers'], 'F', S[v]['F_median'], 'IQR', S[v]['F_q25'], S[v]['F_q75'], flush=True)
    json.dump(dict(summary=S, per_singer=R, bands=BANDS), open('../renders/sv_vowel_targets.json', 'w'), indent=1)
    return S


if __name__ == '__main__':
    run()
