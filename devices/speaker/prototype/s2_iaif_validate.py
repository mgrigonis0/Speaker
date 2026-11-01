"""S2w validation of iaif.py.
A: LF pulses with known NAQ (Rd 0.4-2.0, F0 110/140 Hz) through an all-pole male /a/ (Peterson-Barney-like
   formants) + lip radiation (first difference), small noise; IAIF NAQ vs the true pulse NAQ.
B: our engine (layered cover, 4/5.7/7/10 cmH2O): IAIF on the radiated sound vs NAQ of the engine's own glottal
   flow (both at 16 kHz, same cycle code) -> how much the pipeline itself biases the engine's NAQ.
Usage (from prototype/): python3 s2_iaif_validate.py
"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import lfilter, resample_poly
import iaif as I

FS = 16000
FORM = [(730, 60), (1090, 80), (2440, 120), (3400, 175), (4000, 250)]


def vowel_poly(fs):
    a = np.array([1.0])
    for f, b in FORM:
        r = np.exp(-np.pi * b / fs); th = 2 * np.pi * f / fs
        a = np.convolve(a, [1.0, -2 * r * np.cos(th), r * r])
    return a


def part_a():
    rows = []
    rng = np.random.default_rng(1)
    A = vowel_poly(FS)
    for f0 in (110.0, 140.0):
        for Rd in (0.4, 0.6, 0.8, 1.0, 1.4, 2.0):
            U, dU = I.lf_flow(Rd, f0, FS, dur=0.6)
            f0e = FS / round(FS / f0)
            true = I.pulse_measures(U[int(0.1 * FS):], FS, f0e)
            s = np.diff(lfilter([1.0], A, U), prepend=0.0)
            s = s + rng.normal(0, 1e-3 * np.std(s), len(s))
            g, dg = I.iaif(s, FS)
            est = I.pulse_measures(g[int(0.15 * FS):int(0.55 * FS)], FS, f0e)
            rows.append(dict(f0=f0, Rd=Rd, naq_true=round(true['naq'], 3), naq_iaif=round(est['naq'], 3),
                             ratio=round(est['naq'] / true['naq'], 2), n=est['n']))
            print('A', rows[-1], flush=True)
    return rows


def part_b():
    import s2_suite as T, phys_glottis as G, singer as S
    from s2_closing_shape import lp
    rows = []
    for P in (4.0, 5.7, 7.0, 10.0):
        n = int(0.8 * T.FS); ta = float(S.ta_of(P))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), 0.3, dict(LCA=0.5, IA=0.5, PCA=0.0, TA=ta))
        s0 = int(0.3 * T.FS)
        # engine fs 176400 -> 16000 (176400 / 16000 = 441 / 40)
        rad = resample_poly(y[s0:], 40, 441)
        ug = resample_poly(Ug[s0:], 40, 441)
        import parselmouth
        snd = parselmouth.Sound(rad / np.max(np.abs(rad)), FS)
        pit = snd.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400)
        f0 = float(np.nanmedian(np.where(pit.selected_array['frequency'] > 0, pit.selected_array['frequency'], np.nan)))
        true = I.pulse_measures(ug[int(0.05 * FS):], FS, f0)
        g, dg = I.iaif(rad, FS)
        est = I.pulse_measures(g[int(0.1 * FS):int(0.45 * FS)], FS, f0)
        rows.append(dict(P=P, f0=round(f0, 1), naq_true_16k=round(true['naq'], 3), naq_iaif=round(est['naq'], 3),
                         ratio=round(est['naq'] / true['naq'], 2), clq_true=round(true['clq'], 3),
                         clq_iaif=round(est['clq'], 3), n=est['n']))
        print('B', rows[-1], flush=True)
    return rows


if __name__ == '__main__':
    R = dict(lf=part_a(), engine=part_b())
    json.dump(R, open('../renders/s2w_iaif_validate.json', 'w'), indent=1)
