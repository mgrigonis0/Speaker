"""Female singers' vowel targets (G-a held-out check, 2026-11-03): F1-F4 of VocalSet female singers f1-f9,
scales_straight a e i o u. Same method as sv_vowel_targets.py except: formant ceiling 5500 Hz (female tract), and the
frames are the lowest-pitched 30 % of the voiced, loud frames (F0 <= 400 Hz): women's scales start ~A3-C4, so the
F0 <= 200 Hz rule of the male targets leaves nothing; formant estimates at these F0 are biased toward harmonics
(F1 especially): a limitation, reported with the result.
Usage (from prototype/): python3 sv_vowel_targets_f.py -> ../renders/sv_vowel_targets_f.json"""
import glob, json, os
import numpy as np
import parselmouth


def measure(path):
    s = parselmouth.Sound(path)
    pt = s.to_pitch(time_step=0.01, pitch_floor=120, pitch_ceiling=900)
    it = s.to_intensity(time_step=0.01)
    F = s.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500, window_length=0.025)
    t = pt.xs(); f0 = pt.selected_array['frequency']
    lev = np.array([it.get_value(x) for x in t]); top = np.nanmax(lev)
    ok = (f0 > 0) & (f0 <= 400) & (lev > top - 10)
    if ok.sum() < 10: return None
    lim = np.percentile(f0[ok], 30); ts = t[ok & (f0 <= lim)]
    if len(ts) < 8: return None
    fm = [float(np.nanmedian([F.get_value_at_time(i, x) for x in ts])) for i in (1, 2, 3, 4)]
    return dict(F=fm, n=int(len(ts)), f0_med=float(np.median(f0[ok & (f0 <= lim)])))


def run():
    R, S = {}, {}
    for v in 'aeiou':
        rows = {}
        for p in sorted(glob.glob(f'refs/vocalset/female*/scales/straight/*scales_straight_{v}.wav')):
            m = measure(p)
            if m: rows[os.path.basename(p).split('_')[0]] = m
        R[v] = rows
        Fm = np.array([r['F'] for r in rows.values()])
        S[v] = dict(n_singers=len(rows), F_median=np.round(np.median(Fm, 0)).tolist(),
                    F_q25=np.round(np.percentile(Fm, 25, 0)).tolist(), F_q75=np.round(np.percentile(Fm, 75, 0)).tolist(),
                    f0_med=round(float(np.median([r['f0_med'] for r in rows.values()]))))
        print(v, S[v], flush=True)
    json.dump(dict(summary=S, per_singer=R), open('../renders/sv_vowel_targets_f.json', 'w'), indent=1)


if __name__ == '__main__':
    run()
